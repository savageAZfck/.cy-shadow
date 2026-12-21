//! cy_shadow_extract — pure-Rust extractor for a frozen legacy repository.
//!
//! Reads a T0 snapshot with `.git` stripped, scans the full public/dunder API
//! surface of the requested facets, parses 7D SI dimensions, exact rational
//! scales, affine offsets, logarithmic-unit metadata and context declarations.
//! No network access and no repository history are used.

use serde::Serialize;
use std::collections::HashMap;
use std::env;
use std::fs;
use std::path::{Path, PathBuf};

const SELECTED_UNITS: &[&str] = &[
    "meter", "centimeter", "millimeter", "kilometer", "inch", "foot", "yard", "mile",
    "second", "minute", "hour", "day", "gram", "kilogram", "pound", "ounce",
    "ampere", "coulomb", "volt", "ohm", "farad", "weber", "tesla", "henry",
    "hertz", "kelvin", "degree_Celsius", "degree_Fahrenheit", "degree_Rankine",
    "mole", "katal", "candela", "lumen", "lux", "newton", "joule", "calorie",
    "watt", "pascal", "bar", "liter", "hectare", "nautical_mile",
    // Full-surface v2 extensions: logarithmic units + affine variant + power unit.
    "decibel", "decibelmilliwatt", "decibelwatt", "decibelmicrowatt",
    "octave", "degree_Reaumur", "milliwatt",
];

const FACET_ROOTS: &[&str] = &[
    "pint/facets/plain",
    "pint/facets/nonmultiplicative",
    "pint/delegates/formatter",
    "pint/facets/context",
    "pint/facets/numpy",
];

const TARGET_FUNCTIONS: &[(&str, &str)] = &[
    ("pint/facets/plain/quantity.py", "to"),
    ("pint/facets/plain/quantity.py", "to_base_units"),
    ("pint/facets/plain/quantity.py", "to_root_units"),
    ("pint/facets/plain/quantity.py", "to_compact"),
    ("pint/facets/plain/quantity.py", "__eq__"),
    ("pint/facets/plain/quantity.py", "__mul__"),
    ("pint/facets/plain/quantity.py", "__truediv__"),
    ("pint/facets/plain/quantity.py", "__pow__"),
    ("pint/facets/plain/quantity.py", "__add__"),
    ("pint/facets/plain/quantity.py", "__sub__"),
    ("pint/facets/plain/quantity.py", "__format__"),
    ("pint/facets/plain/quantity.py", "__repr__"),
    ("pint/facets/plain/quantity.py", "from_tuple"),
    ("pint/facets/plain/unit.py", "__eq__"),
    ("pint/facets/plain/unit.py", "__mul__"),
    ("pint/facets/plain/unit.py", "__truediv__"),
    ("pint/facets/plain/unit.py", "__pow__"),
    ("pint/facets/plain/unit.py", "__format__"),
    ("pint/facets/plain/unit.py", "__repr__"),
    ("pint/facets/plain/registry.py", "convert"),
    ("pint/facets/plain/registry.py", "parse_units"),
    ("pint/facets/plain/registry.py", "parse_expression"),
    ("pint/facets/nonmultiplicative/definitions.py", "to_reference"),
    ("pint/facets/nonmultiplicative/definitions.py", "from_reference"),
    ("pint/facets/nonmultiplicative/registry.py", "_convert"),
    ("pint/delegates/formatter/plain.py", "format_magnitude"),
    ("pint/delegates/formatter/plain.py", "format_unit"),
    ("pint/delegates/formatter/plain.py", "format_quantity"),
    ("pint/delegates/formatter/full.py", "format_quantity"),
    ("pint/facets/context/registry.py", "context"),
    ("pint/facets/context/registry.py", "_convert"),
    ("pint/facets/numpy/numpy_func.py", "_interp"),
    ("pint/facets/numpy/numpy_func.py", "implement_func"),
    ("pint/facets/numpy/quantity.py", "var"),
    ("pint/facets/numpy/quantity.py", "std"),
];

#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize)]
struct Rational {
    n: i128,
    d: i128,
}

impl Rational {
    fn new(n: i128, d: i128) -> Result<Self, String> {
        if d == 0 {
            return Err("zero denominator".into());
        }
        let (mut n, mut d) = if d < 0 { (-n, -d) } else { (n, d) };
        let g = gcd(n.unsigned_abs(), d.unsigned_abs()) as i128;
        if g != 0 {
            n /= g;
            d /= g;
        }
        Ok(Self { n, d })
    }
    fn int(n: i128) -> Self {
        Self { n, d: 1 }
    }
    fn add(self, o: Self) -> Result<Self, String> {
        let n = self
            .n
            .checked_mul(o.d)
            .and_then(|x| o.n.checked_mul(self.d).and_then(|y| x.checked_add(y)))
            .ok_or("rational add overflow")?;
        let d = self.d.checked_mul(o.d).ok_or("rational add overflow")?;
        Self::new(n, d)
    }
    fn sub(self, o: Self) -> Result<Self, String> {
        self.add(Self { n: -o.n, d: o.d })
    }
    fn mul(self, o: Self) -> Result<Self, String> {
        let n = self.n.checked_mul(o.n).ok_or("rational mul overflow")?;
        let d = self.d.checked_mul(o.d).ok_or("rational mul overflow")?;
        Self::new(n, d)
    }
    fn div(self, o: Self) -> Result<Self, String> {
        if o.n == 0 {
            return Err("division by zero".into());
        }
        self.mul(Self { n: o.d, d: o.n })
    }
    fn pow_i(self, e: i64) -> Result<Self, String> {
        if e == 0 {
            return Ok(Self::int(1));
        }
        let (base, k) = if e < 0 {
            (Self { n: self.d, d: self.n }, (-e) as u32)
        } else {
            (self, e as u32)
        };
        let mut out = Self::int(1);
        for _ in 0..k {
            out = out.mul(base)?;
        }
        Ok(out)
    }
    fn as_f64(self) -> f64 {
        self.n as f64 / self.d as f64
    }
}

fn gcd(mut a: u128, mut b: u128) -> u128 {
    while b != 0 {
        let r = a % b;
        a = b;
        b = r;
    }
    a
}

#[derive(Clone, Debug)]
struct QuantityDef {
    dims: [i64; 7],
    scale: Rational,
    offset: Option<Rational>,
    logbase: Option<Rational>,
    logfactor: Option<Rational>,
    aliases: Vec<String>,
    definition: String,
}

#[derive(Clone)]
struct UnitSource {
    expr: String,
    offset: Option<Rational>,
    logbase: Option<Rational>,
    logfactor: Option<Rational>,
    aliases: Vec<String>,
    definition: String,
}

#[derive(Default)]
struct RegistryDefs {
    units: HashMap<String, UnitSource>,
    aliases: HashMap<String, String>,
    prefixes: Vec<(String, Rational)>,
}

impl RegistryDefs {
    fn resolve(&self, name: &str, stack: &mut Vec<String>) -> Result<QuantityDef, String> {
        if let Some(alias_to) = self.aliases.get(name) {
            if alias_to != name {
                let mut out = self.resolve(alias_to, stack)?;
                out.aliases.push(name.to_string());
                return Ok(out);
            }
        }
        if let Some(src) = self.units.get(name) {
            if stack.iter().any(|x| x == name) {
                return Err(format!("cyclic unit definition at {name}"));
            }
            stack.push(name.to_string());
            let mut q = self.eval_expr(&src.expr, stack)?;
            stack.pop();
            q.aliases.clear();
            if src.offset.is_some() {
                q.offset = src.offset;
            }
            if src.logbase.is_some() {
                q.logbase = src.logbase;
            }
            if src.logfactor.is_some() {
                q.logfactor = src.logfactor;
            }
            if !src.aliases.is_empty() {
                q.aliases.extend(src.aliases.clone());
            }
            q.definition = src.definition.clone();
            return Ok(q);
        }
        let mut prefixes = self.prefixes.clone();
        prefixes.sort_by_key(|(p, _)| std::cmp::Reverse(p.len()));
        for (prefix, factor) in prefixes {
            if let Some(rest) = name.strip_prefix(&prefix) {
                if rest.is_empty() {
                    continue;
                }
                if let Ok(mut q) = self.resolve(rest, stack) {
                    q.scale = q.scale.mul(factor)?;
                    q.aliases.clear();
                    return Ok(q);
                }
            }
        }
        Err(format!("unresolved unit or identifier: {name}"))
    }

    fn eval_expr(&self, expr: &str, stack: &mut Vec<String>) -> Result<QuantityDef, String> {
        let mut p = ExprParser { s: expr.as_bytes(), i: 0, defs: self };
        let q = p.parse_sum(stack)?;
        p.skip_ws();
        if p.i != p.s.len() {
            return Err(format!("trailing tokens in expression: {expr}"));
        }
        Ok(q)
    }
}

struct ExprParser<'a> {
    s: &'a [u8],
    i: usize,
    defs: &'a RegistryDefs,
}

impl<'a> ExprParser<'a> {
    fn skip_ws(&mut self) {
        while self.i < self.s.len() && (self.s[self.i] as char).is_whitespace() {
            self.i += 1;
        }
    }
    fn peek(&mut self) -> Option<u8> {
        self.skip_ws();
        self.s.get(self.i).copied()
    }
    fn parse_sum(&mut self, stack: &mut Vec<String>) -> Result<QuantityDef, String> {
        let mut lhs = self.parse_product(stack)?;
        loop {
            match self.peek() {
                Some(b'+') => {
                    self.i += 1;
                    let rhs = self.parse_product(stack)?;
                    if lhs.dims != rhs.dims {
                        return Err("cannot add quantities with different dims".into());
                    }
                    lhs.scale = lhs.scale.add(rhs.scale)?;
                }
                Some(b'-') => {
                    self.i += 1;
                    let rhs = self.parse_product(stack)?;
                    if lhs.dims != rhs.dims {
                        return Err("cannot subtract quantities with different dims".into());
                    }
                    lhs.scale = lhs.scale.sub(rhs.scale)?;
                }
                _ => break,
            }
        }
        Ok(lhs)
    }
    fn parse_product(&mut self, stack: &mut Vec<String>) -> Result<QuantityDef, String> {
        let mut lhs = self.parse_term(stack)?;
        loop {
            match self.peek() {
                Some(b'*') => {
                    if self.i + 1 < self.s.len() && self.s[self.i + 1] == b'*' {
                        break;
                    }
                    self.i += 1;
                    let rhs = self.parse_term(stack)?;
                    lhs = combine_mul(lhs, rhs)?;
                }
                Some(b'/') => {
                    self.i += 1;
                    let rhs = self.parse_term(stack)?;
                    lhs = combine_div(lhs, rhs)?;
                }
                _ => {
                    self.skip_ws();
                    if let Some(c) = self.s.get(self.i).copied() {
                        if c.is_ascii_alphabetic() || c == b'_' || c == b'(' || c == b'[' {
                            let rhs = self.parse_term(stack)?;
                            lhs = combine_mul(lhs, rhs)?;
                            continue;
                        }
                    }
                    break;
                }
            }
        }
        Ok(lhs)
    }
    fn parse_term(&mut self, stack: &mut Vec<String>) -> Result<QuantityDef, String> {
        let mut base = self.parse_primary(stack)?;
        loop {
            self.skip_ws();
            if self.i + 1 < self.s.len() && self.s[self.i] == b'*' && self.s[self.i + 1] == b'*' {
                self.i += 2;
                self.skip_ws();
                let neg = if self.peek() == Some(b'-') { self.i += 1; true } else { false };
                self.skip_ws();
                let start = self.i;
                while self.i < self.s.len() && (self.s[self.i] as char).is_ascii_digit() {
                    self.i += 1;
                }
                if start == self.i {
                    return Err("expected integer exponent after **".into());
                }
                let mut e: i64 = std::str::from_utf8(&self.s[start..self.i])
                    .map_err(|_| "bad exponent")?
                    .parse()
                    .map_err(|_| "bad exponent")?;
                if neg {
                    e = -e;
                }
                for v in &mut base.dims {
                    *v = v.checked_mul(e).ok_or("dim overflow")?;
                }
                base.scale = base.scale.pow_i(e)?;
                base.aliases.clear();
                base.logbase = None;
                base.logfactor = None;
            } else {
                break;
            }
        }
        Ok(base)
    }
    fn parse_primary(&mut self, stack: &mut Vec<String>) -> Result<QuantityDef, String> {
        self.skip_ws();
        let Some(c) = self.peek() else {
            return Err("unexpected end of expression".into());
        };
        if c == b'(' {
            self.i += 1;
            let q = self.parse_sum(stack)?;
            self.skip_ws();
            if self.peek() != Some(b')') {
                return Err("missing ')'".into());
            }
            self.i += 1;
            return Ok(q);
        }
        if c == b'[' {
            self.i += 1;
            let start = self.i;
            while self.i < self.s.len() && self.s[self.i] != b']' {
                self.i += 1;
            }
            if self.i >= self.s.len() {
                return Err("unterminated dimension token".into());
            }
            let dim = std::str::from_utf8(&self.s[start..self.i])
                .map_err(|_| "bad dimension")?
                .trim()
                .to_string();
            self.i += 1;
            let mut dims = [0i64; 7];
            match dim.as_str() {
                "length" => dims[0] = 1,
                "mass" => dims[1] = 1,
                "time" => dims[2] = 1,
                "current" => dims[3] = 1,
                "temperature" => dims[4] = 1,
                "substance" => dims[5] = 1,
                "luminosity" | "luminous_intensity" => dims[6] = 1,
                "" => {}
                other => return Err(format!("unsupported dimension [{other}]")),
            }
            let scale = if dim == "mass" {
                Rational::new(1, 1000)?
            } else {
                Rational::int(1)
            };
            return Ok(QuantityDef {
                dims,
                scale,
                offset: None,
                logbase: None,
                logfactor: None,
                aliases: Vec::new(),
                definition: String::new(),
            });
        }
        if c.is_ascii_digit() || c == b'.' {
            return self.parse_number();
        }
        if c.is_ascii_alphabetic() || c == b'_' {
            let start = self.i;
            while self.i < self.s.len() {
                let ch = self.s[self.i] as char;
                if ch.is_ascii_alphanumeric() || ch == '_' {
                    self.i += 1;
                } else {
                    break;
                }
            }
            let name = std::str::from_utf8(&self.s[start..self.i])
                .map_err(|_| "bad identifier")?
                .to_string();
            return self.defs.resolve(&name, stack);
        }
        Err(format!("unexpected char {:?}", c as char))
    }
    fn parse_number(&mut self) -> Result<QuantityDef, String> {
        self.skip_ws();
        let start = self.i;
        while self.i < self.s.len() && (self.s[self.i] as char).is_ascii_digit() {
            self.i += 1;
        }
        if self.i < self.s.len() && self.s[self.i] == b'.' {
            self.i += 1;
            while self.i < self.s.len() && (self.s[self.i] as char).is_ascii_digit() {
                self.i += 1;
            }
        }
        if self.i < self.s.len() && (self.s[self.i] == b'e' || self.s[self.i] == b'E') {
            let save = self.i;
            self.i += 1;
            if self.i < self.s.len() && (self.s[self.i] == b'+' || self.s[self.i] == b'-') {
                self.i += 1;
            }
            let ds = self.i;
            while self.i < self.s.len() && (self.s[self.i] as char).is_ascii_digit() {
                self.i += 1;
            }
            if ds == self.i {
                self.i = save;
            }
        }
        let raw = std::str::from_utf8(&self.s[start..self.i]).map_err(|_| "bad number")?;
        let r = parse_decimal_rational(raw)?;
        Ok(QuantityDef {
            dims: [0; 7],
            scale: r,
            offset: None,
            logbase: None,
            logfactor: None,
            aliases: Vec::new(),
            definition: String::new(),
        })
    }
}

fn parse_decimal_rational(raw: &str) -> Result<Rational, String> {
    let s = raw.trim();
    let (mant, exp) = match s.find(['e', 'E']) {
        Some(i) => (&s[..i], s[i + 1..].parse::<i32>().map_err(|_| format!("bad exponent in {raw}"))?),
        None => (s, 0),
    };
    let (int_part, frac_part) = match mant.split_once('.') {
        Some((a, b)) => (a, b),
        None => (mant, ""),
    };
    let digits = format!("{int_part}{frac_part}");
    let digits = digits.trim_start_matches('0');
    let mut n: i128 = if digits.is_empty() { 0 } else { digits.parse().map_err(|_| format!("number too large: {raw}"))? };
    let mut d: i128 = 1;
    let shift = exp - frac_part.len() as i32;
    if shift >= 0 {
        for _ in 0..shift {
            n = n.checked_mul(10).ok_or("number overflow")?;
        }
    } else {
        for _ in 0..(-shift) {
            d = d.checked_mul(10).ok_or("number overflow")?;
        }
    }
    Rational::new(n, d)
}

fn combine_mul(a: QuantityDef, b: QuantityDef) -> Result<QuantityDef, String> {
    let mut dims = [0i64; 7];
    for i in 0..7 {
        dims[i] = a.dims[i] + b.dims[i];
    }
    Ok(QuantityDef {
        dims,
        scale: a.scale.mul(b.scale)?,
        offset: None,
        logbase: None,
        logfactor: None,
        aliases: Vec::new(),
        definition: String::new(),
    })
}
fn combine_div(a: QuantityDef, b: QuantityDef) -> Result<QuantityDef, String> {
    let mut dims = [0i64; 7];
    for i in 0..7 {
        dims[i] = a.dims[i] - b.dims[i];
    }
    Ok(QuantityDef {
        dims,
        scale: a.scale.div(b.scale)?,
        offset: None,
        logbase: None,
        logfactor: None,
        aliases: Vec::new(),
        definition: String::new(),
    })
}

fn parse_definitions(text: &str) -> (RegistryDefs, Vec<ContextEntry>) {
    let mut defs = RegistryDefs::default();
    let mut contexts = Vec::new();
    for raw_line in text.lines() {
        let line = match raw_line.find('#') {
            Some(i) => &raw_line[..i],
            None => raw_line,
        };
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        if line.starts_with("@context") {
            let rest = line.trim_start_matches("@context").trim();
            let (params, name_part) = if let Some(inner) = rest.strip_prefix('(') {
                if let Some((p, r)) = inner.split_once(')') {
                    (p.trim().to_string(), r.trim().to_string())
                } else {
                    (String::new(), rest.to_string())
                }
            } else {
                (String::new(), rest.to_string())
            };
            let names: Vec<String> = name_part.split('=').map(|s| s.trim().to_string()).filter(|s| !s.is_empty()).collect();
            if let Some(canonical) = names.first() {
                let defaults: Vec<ContextParam> = params
                    .split(',')
                    .filter_map(|row| {
                        let row = row.trim();
                        if row.is_empty() {
                            return None;
                        }
                        let (name, val) = row.split_once('=').unwrap_or((row, "0"));
                        Some(ContextParam { name: name.trim().to_string(), value: val.trim().to_string() })
                    })
                    .collect();
                contexts.push(ContextEntry {
                    name: canonical.clone(),
                    aliases: names.iter().skip(1).cloned().collect(),
                    defaults,
                    declaration: line.to_string(),
                });
            }
            continue;
        }
        if line.starts_with('@') {
            continue;
        }
        let parts: Vec<&str> = line.split('=').map(|s| s.trim()).collect();
        if parts.len() < 2 {
            continue;
        }
        let lhs = parts[0].trim();
        if lhs.is_empty() || lhs.starts_with('[') {
            continue;
        }
        if lhs.ends_with('-') {
            let pname = lhs.trim_end_matches('-').trim().to_string();
            if let Ok(scale) = parse_scalar_expr(parts[1]) {
                defs.prefixes.push((pname, scale));
                for alias in &parts[2..] {
                    let a = alias.trim().trim_end_matches('-').trim();
                    if !a.is_empty() && a != "_" {
                        defs.prefixes.push((a.to_string(), scale));
                    }
                }
            }
            continue;
        }
        let canonical = lhs.trim().to_string();
        let raw_expr = parts[1].trim();
        if raw_expr.is_empty() {
            continue;
        }
        let mut expr = raw_expr.to_string();
        let mut offset: Option<Rational> = None;
        let mut logbase: Option<Rational> = None;
        let mut logfactor: Option<Rational> = None;
        if raw_expr.contains(';') {
            let pieces: Vec<&str> = raw_expr.split(';').map(|s| s.trim()).collect();
            expr = pieces[0].to_string();
            let mut unsupported = false;
            for attr in &pieces[1..] {
                if let Some(rest) = attr.strip_prefix("offset:") {
                    if let Ok(r) = parse_scalar_expr(rest.trim()) {
                        if r.n != 0 {
                            offset = Some(r);
                        }
                    } else {
                        unsupported = true;
                    }
                } else if let Some(rest) = attr.strip_prefix("logbase:") {
                    match parse_scalar_expr(rest.trim()) {
                        Ok(r) => logbase = Some(r),
                        Err(_) => unsupported = true,
                    }
                } else if let Some(rest) = attr.strip_prefix("logfactor:") {
                    match parse_scalar_expr(rest.trim()) {
                        Ok(r) => logfactor = Some(r),
                        Err(_) => unsupported = true,
                    }
                } else if !attr.is_empty() {
                    unsupported = true;
                }
            }
            if unsupported || expr.is_empty() {
                continue;
            }
        }
        let aliases: Vec<String> = parts[2..]
            .iter()
            .map(|a| a.trim().to_string())
            .filter(|a| !a.is_empty() && a != "_")
            .collect();
        defs.units.insert(
            canonical.clone(),
            UnitSource {
                expr,
                offset,
                logbase,
                logfactor,
                aliases: aliases.clone(),
                definition: line.to_string(),
            },
        );
        for alias in &aliases {
            defs.aliases.insert(alias.clone(), canonical.clone());
        }
    }
    (defs, contexts)
}

fn parse_scalar_expr(expr: &str) -> Result<Rational, String> {
    let mut p = ScalarParser { s: expr.as_bytes(), i: 0 };
    let r = p.parse_sum()?;
    p.skip_ws();
    if p.i != p.s.len() {
        return Err("trailing scalar tokens".into());
    }
    Ok(r)
}
struct ScalarParser<'a> {
    s: &'a [u8],
    i: usize,
}
impl<'a> ScalarParser<'a> {
    fn skip_ws(&mut self) {
        while self.i < self.s.len() && (self.s[self.i] as char).is_whitespace() {
            self.i += 1;
        }
    }
    fn parse_sum(&mut self) -> Result<Rational, String> {
        let mut lhs = self.parse_product()?;
        loop {
            self.skip_ws();
            match self.s.get(self.i) {
                Some(b'+') => {
                    self.i += 1;
                    lhs = lhs.add(self.parse_product()?)?;
                }
                Some(b'-') => {
                    self.i += 1;
                    lhs = lhs.sub(self.parse_product()?)?;
                }
                _ => break,
            }
        }
        Ok(lhs)
    }
    fn parse_product(&mut self) -> Result<Rational, String> {
        let mut lhs = self.parse_power()?;
        loop {
            self.skip_ws();
            if self.s.get(self.i) == Some(&b'*') && self.s.get(self.i + 1) == Some(&b'*') {
                break;
            }
            match self.s.get(self.i) {
                Some(b'*') => {
                    self.i += 1;
                    lhs = lhs.mul(self.parse_power()?)?;
                }
                Some(b'/') => {
                    self.i += 1;
                    lhs = lhs.div(self.parse_power()?)?;
                }
                _ => break,
            }
        }
        Ok(lhs)
    }
    fn parse_power(&mut self) -> Result<Rational, String> {
        let mut base = self.parse_primary()?;
        loop {
            self.skip_ws();
            if self.s.get(self.i) == Some(&b'*') && self.s.get(self.i + 1) == Some(&b'*') {
                self.i += 2;
                self.skip_ws();
                let neg = if self.s.get(self.i) == Some(&b'-') { self.i += 1; true } else { false };
                let start = self.i;
                while self.i < self.s.len() && (self.s[self.i] as char).is_ascii_digit() {
                    self.i += 1;
                }
                if start == self.i {
                    return Err("bad scalar exponent".into());
                }
                let mut e: i64 = std::str::from_utf8(&self.s[start..self.i]).unwrap().parse().unwrap();
                if neg {
                    e = -e;
                }
                base = base.pow_i(e)?;
            } else {
                break;
            }
        }
        Ok(base)
    }
    fn parse_primary(&mut self) -> Result<Rational, String> {
        self.skip_ws();
        if self.s.get(self.i) == Some(&b'(') {
            self.i += 1;
            let r = self.parse_sum()?;
            self.skip_ws();
            if self.s.get(self.i) != Some(&b')') {
                return Err("missing ')'".into());
            }
            self.i += 1;
            return Ok(r);
        }
        if self.s.get(self.i) == Some(&b'-') {
            self.i += 1;
            let r = self.parse_primary()?;
            return Ok(Rational { n: -r.n, d: r.d });
        }
        if self.s.get(self.i) == Some(&b'+') {
            self.i += 1;
            return self.parse_primary();
        }
        let start = self.i;
        while self.i < self.s.len() && (self.s[self.i] as char).is_ascii_digit() {
            self.i += 1;
        }
        if self.i < self.s.len() && self.s[self.i] == b'.' {
            self.i += 1;
            while self.i < self.s.len() && (self.s[self.i] as char).is_ascii_digit() {
                self.i += 1;
            }
        }
        if self.i < self.s.len() && (self.s[self.i] == b'e' || self.s[self.i] == b'E') {
            self.i += 1;
            if self.i < self.s.len() && (self.s[self.i] == b'+' || self.s[self.i] == b'-') {
                self.i += 1;
            }
            while self.i < self.s.len() && (self.s[self.i] as char).is_ascii_digit() {
                self.i += 1;
            }
        }
        if start == self.i {
            return Err("expected scalar".into());
        }
        let raw = std::str::from_utf8(&self.s[start..self.i]).map_err(|_| "bad scalar")?;
        parse_decimal_rational(raw)
    }
}

#[derive(Serialize)]
struct Manifest {
    schema: String,
    snapshot: Snapshot,
    target_repo: String,
    inputs: Vec<InterfacePort>,
    state_fields: Vec<InterfacePort>,
    outputs: Vec<InterfacePort>,
    domain_bounds: DomainBounds,
    functions: Vec<FunctionSig>,
    api_surface: Vec<ApiEntry>,
    api_surface_stats: ApiSurfaceStats,
    contexts: Vec<ContextEntry>,
    units: Vec<UnitEntry>,
}

#[derive(Serialize)]
struct Snapshot {
    label: String,
    frozen_repo_path: String,
    git_history_present: bool,
    definitions_fingerprint_fnv1a64: String,
}

#[derive(Serialize)]
struct InterfacePort {
    name: String,
    ty: String,
    role: String,
    description: String,
}

#[derive(Serialize)]
struct DomainBounds {
    dimension_basis: Vec<String>,
    unit_count: usize,
    max_factors_per_expression: usize,
    exponent_min: i64,
    exponent_max: i64,
    value_min: f64,
    value_max: f64,
    boundary_values: Vec<f64>,
    min_inputs: usize,
}

#[derive(Serialize)]
struct FunctionSig {
    file: String,
    name: String,
    signature: String,
    extractor: String,
}

#[derive(Clone, Serialize)]
struct ApiEntry {
    file: String,
    class: Option<String>,
    name: String,
    kind: String,
    visibility: String,
    decorators: Vec<String>,
    signature: String,
}

#[derive(Serialize)]
struct ApiSurfaceStats {
    scanned_roots: Vec<String>,
    files_scanned: usize,
    total_entries: usize,
    public_methods: usize,
    dunder_methods: usize,
    public_functions: usize,
    private_skipped: usize,
}

#[derive(Clone, Serialize)]
struct ContextParam {
    name: String,
    value: String,
}

#[derive(Clone, Serialize)]
struct ContextEntry {
    name: String,
    aliases: Vec<String>,
    defaults: Vec<ContextParam>,
    declaration: String,
}

#[derive(Serialize)]
struct UnitEntry {
    id: usize,
    name: String,
    aliases: Vec<String>,
    dims: [i64; 7],
    scale_num: i64,
    scale_den: i64,
    scale_f64: f64,
    offset_num: Option<i64>,
    offset_den: Option<i64>,
    offset_f64: Option<f64>,
    is_logarithmic: bool,
    logbase_num: Option<i64>,
    logbase_den: Option<i64>,
    logbase_f64: Option<f64>,
    logfactor_num: Option<i64>,
    logfactor_den: Option<i64>,
    logfactor_f64: Option<f64>,
    definition: String,
}

fn fnv1a64(bytes: &[u8]) -> u64 {
    let mut h: u64 = 0xcbf29ce484222325;
    for &b in bytes {
        h ^= b as u64;
        h = h.wrapping_mul(0x100000001b3);
    }
    h
}

fn collect_py_files(dir: &Path, out: &mut Vec<PathBuf>) {
    let Ok(rd) = fs::read_dir(dir) else { return };
    let mut entries: Vec<PathBuf> = rd.filter_map(|e| e.ok().map(|e| e.path())).collect();
    entries.sort();
    for p in entries {
        if p.is_dir() {
            collect_py_files(&p, out);
        } else if p.extension().and_then(|s| s.to_str()) == Some("py") {
            out.push(p);
        }
    }
}

fn scan_api_surface(repo: &Path) -> (Vec<ApiEntry>, ApiSurfaceStats) {
    let mut files = Vec::new();
    for root in FACET_ROOTS {
        collect_py_files(&repo.join(root), &mut files);
    }
    let mut entries = Vec::new();
    let mut public_methods = 0usize;
    let mut dunder_methods = 0usize;
    let mut public_functions = 0usize;
    let mut private_skipped = 0usize;
    let mut files_scanned = 0usize;
    for path in &files {
        let Ok(text) = fs::read_to_string(path) else { continue };
        files_scanned += 1;
        let rel = path.strip_prefix(repo).unwrap_or(path).to_string_lossy().replace('\\', "/");
        let lines: Vec<&str> = text.lines().collect();
        let mut class_stack: Vec<(usize, String)> = Vec::new();
        let mut pending_decorators: Vec<String> = Vec::new();
        let mut class_header_open = false;
        let mut i = 0usize;
        while i < lines.len() {
            let raw = lines[i];
            let trimmed = raw.trim_start();
            let indent = raw.len() - trimmed.len();
            if trimmed.is_empty() || trimmed.starts_with('#') {
                i += 1;
                continue;
            }
            if class_header_open {
                if trimmed.contains(':') {
                    class_header_open = false;
                }
                i += 1;
                continue;
            }
            while class_stack.last().map(|(ci, _)| indent <= *ci).unwrap_or(false) {
                class_stack.pop();
            }
            if trimmed.starts_with('@') {
                pending_decorators.push(trimmed.trim_start_matches('@').to_string());
                i += 1;
                continue;
            }
            if trimmed.starts_with("class ") {
                let name = trimmed
                    .trim_start_matches("class ")
                    .split(|c: char| c == '(' || c == ':' || c.is_whitespace())
                    .next()
                    .unwrap_or("")
                    .trim()
                    .to_string();
                class_stack.push((indent, name));
                if !trimmed.contains(':') {
                    class_header_open = true;
                }
                pending_decorators.clear();
                i += 1;
                continue;
            }
            let is_async = trimmed.starts_with("async def ");
            let def_trimmed = if is_async { trimmed.trim_start_matches("async def ") } else { trimmed.trim_start_matches("def ") };
            if (trimmed.starts_with("def ") || is_async) && !def_trimmed.is_empty() && def_trimmed.contains('(') {
                let name = def_trimmed.split('(').next().unwrap_or("").trim().to_string();
                let is_dunder = name.starts_with("__") && name.ends_with("__") && name.len() > 4;
                let is_public = !name.starts_with('_');
                let in_class = class_stack.last().map(|(ci, _)| indent > *ci).unwrap_or(false);
                let kind = if is_dunder {
                    "dunder"
                } else if is_public && in_class {
                    "public_method"
                } else if is_public {
                    "public_function"
                } else {
                    "private"
                };
                if is_dunder || is_public {
                    if in_class {
                        if is_dunder { dunder_methods += 1; } else { public_methods += 1; }
                    } else if is_public {
                        public_functions += 1;
                    }
                    let signature = collect_signature(&lines, i, indent);
                    let class = if in_class { class_stack.last().map(|(_, n)| n.clone()) } else { None };
                    entries.push(ApiEntry {
                        file: rel.clone(),
                        class,
                        name: name.clone(),
                        kind: kind.to_string(),
                        visibility: if is_dunder { "operator".into() } else { "public".into() },
                        decorators: pending_decorators.clone(),
                        signature,
                    });
                } else {
                    private_skipped += 1;
                }
            }
            pending_decorators.clear();
            i += 1;
        }
    }
    let stats = ApiSurfaceStats {
        scanned_roots: FACET_ROOTS.iter().map(|s| s.to_string()).collect(),
        files_scanned,
        total_entries: entries.len(),
        public_methods,
        dunder_methods,
        public_functions,
        private_skipped,
    };
    (entries, stats)
}

fn collect_signature(lines: &[&str], start: usize, indent: usize) -> String {
    let mut out = String::new();
    let mut depth = 0i32;
    let mut seen_open = false;
    for line in lines.iter().skip(start) {
        let t = line.trim();
        out.push_str(t);
        out.push(' ');
        for ch in t.chars() {
            if ch == '(' { depth += 1; seen_open = true; }
            if ch == ')' { depth -= 1; }
        }
        if seen_open && depth <= 0 && (t.contains(':') || t.ends_with("->")) {
            break;
        }
        if out.len() > 520 || (line.len() - line.trim_start().len()) <= indent && out.len() > 10 && t.ends_with(':') {
            break;
        }
    }
    out.split(":\n").next().unwrap_or(&out).trim().trim_end_matches(':').trim().chars().take(480).collect()
}

fn extract_functions(repo: &Path) -> Vec<FunctionSig> {
    let mut out = Vec::new();
    for (rel, target_name) in TARGET_FUNCTIONS {
        let path = repo.join(rel);
        let Ok(text) = fs::read_to_string(&path) else { continue };
        let lines: Vec<&str> = text.lines().collect();
        for (i, line) in lines.iter().enumerate() {
            let t = line.trim_start();
            let needle = format!("def {target_name}(");
            if !(t.starts_with(&needle) || t.starts_with(&format!("async {needle}"))) {
                continue;
            }
            let sig = collect_signature(&lines, i, line.len() - t.len());
            out.push(FunctionSig {
                file: rel.to_string(),
                name: target_name.to_string(),
                signature: sig,
                extractor: "line-start def signature scan; frozen snapshot only".into(),
            });
            break;
        }
    }
    out
}

fn arg_value(args: &[String], flag: &str) -> Option<String> {
    let mut i = 1;
    while i + 1 < args.len() {
        if args[i] == flag {
            return Some(args[i + 1].clone());
        }
        i += 1;
    }
    None
}

fn collect_positionals(args: &[String]) -> Vec<String> {
    let mut out = Vec::new();
    let mut i = 1;
    while i < args.len() {
        if args[i].starts_with("--") {
            i += 2;
            continue;
        }
        out.push(args[i].clone());
        i += 1;
    }
    out
}

#[derive(Serialize)]
struct SnapshotV4 {
    label: String,
    frozen_repo_path: String,
    git_history_present: bool,
    t0_commit: String,
    t0_date: String,
}

#[derive(Serialize)]
struct ApiSurfaceStatsV4 {
    scanned_roots: Vec<String>,
    files_scanned: usize,
    total_entries: usize,
    public_methods: usize,
    dunder_methods: usize,
    public_functions: usize,
    public_classes: usize,
    public_values: usize,
    public_types: usize,
    private_skipped: usize,
}

#[derive(Serialize)]
struct ManifestV4 {
    schema: String,
    target_repo: String,
    language: String,
    snapshot: SnapshotV4,
    api_surface: Vec<ApiEntry>,
    api_surface_stats: ApiSurfaceStatsV4,
}

fn should_skip_dir(name: &str) -> bool {
    matches!(
        name,
        ".git" | "node_modules" | "target" | "dist" | "build" | "docs" | "doc"
            | "test" | "tests" | "__tests__" | "spec" | "specs" | "testing"
            | "benchmarks" | "benchmark" | "examples" | "example" | "vendor"
            | ".github" | "coverage" | "site" | "website" | ".venv" | "venv"
            | "__pycache__" | "testdata" | "fixtures" | "e2e"
    )
}

fn collect_lang_files(dir: &Path, exts: &[&str], out: &mut Vec<PathBuf>) {
    let Ok(rd) = fs::read_dir(dir) else { return };
    let mut entries: Vec<PathBuf> = rd.filter_map(|e| e.ok().map(|e| e.path())).collect();
    entries.sort();
    for p in entries {
        let name = p.file_name().and_then(|s| s.to_str()).unwrap_or("");
        if p.is_dir() {
            if should_skip_dir(name) {
                continue;
            }
            collect_lang_files(&p, exts, out);
        } else if let Some(ext) = p.extension().and_then(|s| s.to_str()) {
            if exts.contains(&ext) {
                out.push(p);
            }
        }
    }
}

fn scan_python_files(repo: &Path, files: &[PathBuf]) -> (Vec<ApiEntry>, ApiSurfaceStatsV4) {
    let mut entries = Vec::new();
    let mut public_methods = 0usize;
    let mut dunder_methods = 0usize;
    let mut public_functions = 0usize;
    let mut public_classes = 0usize;
    let mut private_skipped = 0usize;
    let mut files_scanned = 0usize;
    for path in files {
        let Ok(text) = fs::read_to_string(path) else { continue };
        files_scanned += 1;
        let rel = path.strip_prefix(repo).unwrap_or(path).to_string_lossy().replace('\\', "/");
        let lines: Vec<&str> = text.lines().collect();
        let mut class_stack: Vec<(usize, String)> = Vec::new();
        let mut pending_decorators: Vec<String> = Vec::new();
        let mut class_header_open = false;
        let mut i = 0usize;
        while i < lines.len() {
            let raw = lines[i];
            let trimmed = raw.trim_start();
            let indent = raw.len() - trimmed.len();
            if trimmed.is_empty() || trimmed.starts_with('#') {
                i += 1;
                continue;
            }
            if class_header_open {
                if trimmed.contains(':') {
                    class_header_open = false;
                }
                i += 1;
                continue;
            }
            while class_stack.last().map(|(ci, _)| indent <= *ci).unwrap_or(false) {
                class_stack.pop();
            }
            if trimmed.starts_with('@') {
                pending_decorators.push(trimmed.trim_start_matches('@').to_string());
                i += 1;
                continue;
            }
            if trimmed.starts_with("class ") {
                let name = trimmed
                    .trim_start_matches("class ")
                    .split(|c: char| c == '(' || c == ':' || c.is_whitespace())
                    .next()
                    .unwrap_or("")
                    .trim()
                    .to_string();
                let is_public = !name.starts_with('_');
                if is_public && !name.is_empty() {
                    public_classes += 1;
                    entries.push(ApiEntry {
                        file: rel.clone(),
                        class: class_stack.last().map(|(_, n)| n.clone()),
                        name: name.clone(),
                        kind: "public_class".into(),
                        visibility: "public".into(),
                        decorators: pending_decorators.clone(),
                        signature: trimmed.chars().take(480).collect(),
                    });
                }
                class_stack.push((indent, name));
                if !trimmed.contains(':') {
                    class_header_open = true;
                }
                pending_decorators.clear();
                i += 1;
                continue;
            }
            let is_async = trimmed.starts_with("async def ");
            let def_trimmed = if is_async {
                trimmed.trim_start_matches("async def ")
            } else {
                trimmed.trim_start_matches("def ")
            };
            if (trimmed.starts_with("def ") || is_async) && !def_trimmed.is_empty() && def_trimmed.contains('(') {
                let name = def_trimmed.split('(').next().unwrap_or("").trim().to_string();
                let is_dunder = name.starts_with("__") && name.ends_with("__") && name.len() > 4;
                let is_public = !name.starts_with('_');
                let in_class = class_stack.last().map(|(ci, _)| indent > *ci).unwrap_or(false);
                let kind = if is_dunder {
                    "dunder"
                } else if is_public && in_class {
                    "public_method"
                } else if is_public {
                    "public_function"
                } else {
                    "private"
                };
                if is_dunder || is_public {
                    if in_class {
                        if is_dunder { dunder_methods += 1; } else { public_methods += 1; }
                    } else {
                        public_functions += 1;
                    }
                    let signature = collect_signature(&lines, i, indent);
                    entries.push(ApiEntry {
                        file: rel.clone(),
                        class: if in_class { class_stack.last().map(|(_, n)| n.clone()) } else { None },
                        name,
                        kind: kind.to_string(),
                        visibility: if is_dunder { "operator".into() } else { "public".into() },
                        decorators: pending_decorators.clone(),
                        signature,
                    });
                } else {
                    private_skipped += 1;
                }
            }
            pending_decorators.clear();
            i += 1;
        }
    }
    let stats = ApiSurfaceStatsV4 {
        scanned_roots: files.iter().take(1).map(|p| p.parent().unwrap_or(repo).to_string_lossy().to_string()).collect(),
        files_scanned,
        total_entries: entries.len(),
        public_methods,
        dunder_methods,
        public_functions,
        public_classes,
        public_values: 0,
        public_types: 0,
        private_skipped,
    };
    (entries, stats)
}

fn scan_js_files(repo: &Path, files: &[PathBuf]) -> (Vec<ApiEntry>, ApiSurfaceStatsV4) {
    let mut entries = Vec::new();
    let mut public_functions = 0usize;
    let mut public_classes = 0usize;
    let mut public_values = 0usize;
    let mut public_types = 0usize;
    let mut private_skipped = 0usize;
    let mut files_scanned = 0usize;
    for path in files {
        let Ok(text) = fs::read_to_string(path) else { continue };
        files_scanned += 1;
        let rel = path.strip_prefix(repo).unwrap_or(path).to_string_lossy().replace('\\', "/");
        let lines: Vec<&str> = text.lines().collect();
        let mut i = 0usize;
        while i < lines.len() {
            let raw = lines[i];
            let t = raw.trim_start();
            if t.is_empty() || t.starts_with("//") || t.starts_with('*') || t.starts_with("/*") {
                i += 1;
                continue;
            }
            let mut rest: Option<(&str, &str)> = None;
            if let Some(r) = t.strip_prefix("export default async function ") {
                rest = Some(("public_function", r));
            } else if let Some(r) = t.strip_prefix("export default function ") {
                rest = Some(("public_function", r));
            } else if let Some(r) = t.strip_prefix("export default class ") {
                rest = Some(("public_class", r));
            } else if let Some(r) = t.strip_prefix("export async function ") {
                rest = Some(("public_function", r));
            } else if let Some(r) = t.strip_prefix("export function ") {
                rest = Some(("public_function", r));
            } else if let Some(r) = t.strip_prefix("export declare function ") {
                rest = Some(("public_function", r));
            } else if let Some(r) = t.strip_prefix("export abstract class ") {
                rest = Some(("public_class", r));
            } else if let Some(r) = t.strip_prefix("export class ") {
                rest = Some(("public_class", r));
            } else if let Some(r) = t.strip_prefix("export const enum ") {
                rest = Some(("public_type", r));
            } else if let Some(r) = t.strip_prefix("export enum ") {
                rest = Some(("public_type", r));
            } else if let Some(r) = t.strip_prefix("export interface ") {
                rest = Some(("public_type", r));
            } else if let Some(r) = t.strip_prefix("export type ") {
                rest = Some(("public_type", r));
            } else if let Some(r) = t.strip_prefix("export const ") {
                rest = Some(("public_value", r));
            } else if let Some(r) = t.strip_prefix("export let ") {
                rest = Some(("public_value", r));
            } else if let Some(r) = t.strip_prefix("export var ") {
                rest = Some(("public_value", r));
            } else if let Some(r) = t.strip_prefix("export default ") {
                rest = Some(("public_value", r));
            } else if let Some(r) = t.strip_prefix("module.exports.") {
                rest = Some(("public_value", r));
            } else if let Some(r) = t.strip_prefix("exports.") {
                rest = Some(("public_value", r));
            }
            if let Some((kind, r)) = rest {
                let name = r
                    .trim_start()
                    .split(|c: char| !(c.is_ascii_alphanumeric() || c == '_' || c == '$'))
                    .next()
                    .unwrap_or("")
                    .to_string();
                if name.is_empty() {
                    i += 1;
                    continue;
                }
                let is_private = name.starts_with('_');
                if is_private {
                    private_skipped += 1;
                    i += 1;
                    continue;
                }
                match kind {
                    "public_function" => public_functions += 1,
                    "public_class" => public_classes += 1,
                    "public_type" => public_types += 1,
                    _ => public_values += 1,
                }
                let mut sig = String::new();
                let mut j = i;
                while j < lines.len() && sig.len() < 360 {
                    let l = lines[j].trim();
                    sig.push_str(l);
                    sig.push(' ');
                    if l.contains('{') || l.contains(';') || l.contains('=') && !l.contains("=>") || j > i + 4 {
                        break;
                    }
                    j += 1;
                }
                let sig = sig.trim().chars().take(460).collect::<String>();
                entries.push(ApiEntry {
                    file: rel.clone(),
                    class: None,
                    name,
                    kind: kind.to_string(),
                    visibility: "public".into(),
                    decorators: Vec::new(),
                    signature: sig,
                });
            }
            i += 1;
        }
    }
    let stats = ApiSurfaceStatsV4 {
        scanned_roots: files.iter().take(1).map(|p| p.parent().unwrap_or(repo).to_string_lossy().to_string()).collect(),
        files_scanned,
        total_entries: entries.len(),
        public_methods: 0,
        dunder_methods: 0,
        public_functions,
        public_classes,
        public_values,
        public_types,
        private_skipped,
    };
    (entries, stats)
}

fn run_multilang(repo: &Path, out_path: &Path, name: &str, lang: &str, meta_path: Option<&str>) {
    if repo.join(".git").exists() {
        eprintln!("✗ cy_shadow_extract: frozen snapshot must not contain .git history: {}", repo.display());
        std::process::exit(1);
    }
    let lang_norm = lang.to_ascii_lowercase();
    let exts: &[&str] = if lang_norm.starts_with("py") {
        &["py", "pyi"]
    } else {
        &["ts", "tsx", "mts", "cts", "js", "jsx", "mjs", "cjs"]
    };
    let mut files = Vec::new();
    collect_lang_files(repo, exts, &mut files);
    let (entries, stats) = if lang_norm.starts_with("py") {
        scan_python_files(repo, &files)
    } else {
        scan_js_files(repo, &files)
    };
    let mut t0_commit = String::new();
    let mut t0_date = String::new();
    if let Some(mp) = meta_path {
        if let Ok(text) = fs::read_to_string(mp) {
            if let Ok(v) = serde_json::from_str::<serde_json::Value>(&text) {
                t0_commit = v["t0_commit"].as_str().unwrap_or("").to_string();
                t0_date = v["t0_commit_date"].as_str().unwrap_or("").to_string();
            }
        }
    }
    let manifest = ManifestV4 {
        schema: "cy-shadow.interface.v4-multilang".into(),
        target_repo: name.to_string(),
        language: lang_norm.clone(),
        snapshot: SnapshotV4 {
            label: format!("{name} T0 snapshot {t0_commit}"),
            frozen_repo_path: repo.display().to_string(),
            git_history_present: repo.join(".git").exists(),
            t0_commit,
            t0_date,
        },
        api_surface: entries,
        api_surface_stats: stats,
    };
    let json = serde_json::to_string_pretty(&manifest).expect("manifest serialize");
    if let Some(parent) = out_path.parent() {
        let _ = fs::create_dir_all(parent);
    }
    if let Err(e) = fs::write(out_path, json) {
        eprintln!("✗ cannot write {}: {e}", out_path.display());
        std::process::exit(1);
    }
    let s = &manifest.api_surface_stats;
    println!(
        "✓ extracted {} {} API entries from {} files (functions={}, classes={}, values={}, types={}, methods={}, dunders={}, private_skipped={}) -> {}",
        manifest.language, s.total_entries, s.files_scanned,
        s.public_functions, s.public_classes, s.public_values, s.public_types,
        s.public_methods, s.dunder_methods, s.private_skipped, out_path.display()
    );
}

fn main() {
    let raw: Vec<String> = env::args().collect();
    if let Some(lang) = arg_value(&raw, "--language") {
        let name = arg_value(&raw, "--name").unwrap_or_else(|| "unknown".into());
        let meta = arg_value(&raw, "--meta");
        let positional = collect_positionals(&raw);
        let repo = Path::new(positional.get(0).map(|s| s.as_str()).unwrap_or("."));
        let out = Path::new(positional.get(1).map(|s| s.as_str()).unwrap_or("/tmp/cy-shadow-interface.json"));
        run_multilang(repo, out, &name, &lang, meta.as_deref());
        return;
    }
    let args = raw;
    let repo = Path::new(args.get(1).map(|s| s.as_str()).unwrap_or("/tmp/cy_shadow_frozen/pint"));
    let out_path = Path::new(args.get(2).map(|s| s.as_str()).unwrap_or("/tmp/cy-shadow-manifest.json"));

    if repo.join(".git").exists() {
        eprintln!("✗ cy_shadow_extract: frozen snapshot must not contain .git history: {}", repo.display());
        std::process::exit(1);
    }
    let defs_path = repo.join("pint/default_en.txt");
    let defs_text = match fs::read_to_string(&defs_path) {
        Ok(t) => t,
        Err(e) => {
            eprintln!("✗ cannot read {}: {e}", defs_path.display());
            std::process::exit(1);
        }
    };
    let (defs, contexts) = parse_definitions(&defs_text);
    let mut units = Vec::new();
    let mut failures = Vec::new();
    for (idx, name) in SELECTED_UNITS.iter().enumerate() {
        let mut stack = Vec::new();
        match defs.resolve(name, &mut stack) {
            Ok(q) => {
                let n = i64::try_from(q.scale.n).unwrap_or(0);
                let d = i64::try_from(q.scale.d).unwrap_or(1);
                let (on, od, of) = match q.offset {
                    Some(r) => (Some(i64::try_from(r.n).unwrap_or(0)), Some(i64::try_from(r.d).unwrap_or(1)), Some(r.as_f64())),
                    None => (None, None, None),
                };
                let (lbn, lbd, lbf) = match q.logbase {
                    Some(r) => (Some(i64::try_from(r.n).unwrap_or(0)), Some(i64::try_from(r.d).unwrap_or(1)), Some(r.as_f64())),
                    None => (None, None, None),
                };
                let (lfn, lfd, lff) = match q.logfactor {
                    Some(r) => (Some(i64::try_from(r.n).unwrap_or(0)), Some(i64::try_from(r.d).unwrap_or(1)), Some(r.as_f64())),
                    None => (None, None, None),
                };
                let is_log = q.logbase.is_some() && q.logfactor.is_some();
                units.push(UnitEntry {
                    id: idx + 1,
                    name: (*name).to_string(),
                    aliases: q.aliases.clone(),
                    dims: q.dims,
                    scale_num: n,
                    scale_den: d,
                    scale_f64: q.scale.as_f64(),
                    offset_num: on,
                    offset_den: od,
                    offset_f64: of,
                    is_logarithmic: is_log,
                    logbase_num: lbn,
                    logbase_den: lbd,
                    logbase_f64: lbf,
                    logfactor_num: lfn,
                    logfactor_den: lfd,
                    logfactor_f64: lff,
                    definition: q.definition,
                });
            }
            Err(e) => failures.push(format!("{name}: {e}")),
        }
    }
    if !failures.is_empty() {
        eprintln!("✗ unit extraction failures:\n  {}", failures.join("\n  "));
        std::process::exit(1);
    }

    let (api_surface, api_stats) = scan_api_surface(repo);
    let manifest = Manifest {
        schema: "cy-shadow.interface.v3-full-surface".into(),
        snapshot: Snapshot {
            label: "pint T0 snapshot 74b708661577623c0c288933d8ed6271f32a4b8b (2024-12-27)".into(),
            frozen_repo_path: repo.display().to_string(),
            git_history_present: repo.join(".git").exists(),
            definitions_fingerprint_fnv1a64: format!("{:016x}", fnv1a64(defs_text.as_bytes())),
        },
        target_repo: "pint".into(),
        inputs: vec![
            InterfacePort { name: "op".into(), ty: "i64".into(), role: "operation".into(), description: "0..8 core conversion/arithmetic/parse, 9 Decimal affine, 10 format-parse roundtrip, 11 Unit string symmetry, 12 parse_expression type, 13 NaN conversion, 14 log-unit convert/add/sub, 15 context args, 16 interp bounds, 17 offset std/var, 18 repr eval, 19 from_tuple validation, 20 to_compact, 21 Decimal multiplicative precision".into() },
            InterfacePort { name: "v1/v2/v3/v4".into(), ty: "f64".into(), role: "magnitudes".into(), description: "boundary/random magnitudes and auxiliary test values".into() },
            InterfacePort { name: "expr_a/expr_b".into(), ty: "[u64; 4]".into(), role: "unit_expression".into(), description: "two (unit_id, exponent) factors; id 0 is dimensionless".into() },
            InterfacePort { name: "k/syn/flags/mag_kind".into(), ty: "i64".into(), role: "mode_selectors".into(), description: "operation-specific selector, syntax, side/flag and magnitude kind (0 float, 1 Decimal, 2 Decimal registry)".into() },
        ],
        state_fields: vec![
            InterfacePort { name: "unit_cache".into(), ty: "map[str, Unit]".into(), role: "registry_state".into(), description: "pint UnitRegistry parse/unit cache".into() },
            InterfacePort { name: "dimension_exponents".into(), ty: "[i64; 7]".into(), role: "canonical_state".into(), description: "exact L,M,T,I,Theta,N,J exponent vector".into() },
            InterfacePort { name: "scale_rational".into(), ty: "Rational".into(), role: "canonical_state".into(), description: "exact rational scale relative to SI base units".into() },
            InterfacePort { name: "affine_offset".into(), ty: "Option<Rational>".into(), role: "canonical_state".into(), description: "to_reference(v)=v*scale+offset; from_reference(v)=(v-offset)/scale".into() },
            InterfacePort { name: "log_converter".into(), ty: "{logbase,logfactor}".into(), role: "canonical_state".into(), description: "Q_log=logfactor*ln(Q_lin/scale)/ln(logbase); Q_lin=scale*exp(ln(logbase)*Q_log/logfactor)".into() },
        ],
        outputs: vec![
            InterfacePort { name: "status".into(), ty: "ok|err".into(), role: "result".into(), description: "whether the operation completed or raised".into() },
            InterfacePort { name: "magnitude".into(), ty: "f64".into(), role: "result".into(), description: "legacy magnitude or oracle expected value".into() },
            InterfacePort { name: "dims".into(), ty: "[i64; 7]".into(), role: "result".into(), description: "L,M,T,I,Theta,N,J exponents after the operation".into() },
        ],
        domain_bounds: DomainBounds {
            dimension_basis: vec!["[length]".into(), "[mass]".into(), "[time]".into(), "[current]".into(), "[temperature]".into(), "[substance]".into(), "[luminosity]".into()],
            unit_count: units.len(),
            max_factors_per_expression: 2,
            exponent_min: -3,
            exponent_max: 3,
            value_min: -1e12,
            value_max: 1e12,
            boundary_values: vec![0.0, 1.0, -1.0, 2.0, -2.0, 10.0, -10.0, 1e6, -1e6, 1e12, -1e12],
            min_inputs: 150_000,
        },
        functions: extract_functions(repo),
        api_surface,
        api_surface_stats: api_stats,
        contexts,
        units,
    };
    let json = serde_json::to_string_pretty(&manifest).expect("manifest serialize");
    if let Some(parent) = out_path.parent() {
        let _ = fs::create_dir_all(parent);
    }
    if let Err(e) = fs::write(out_path, json) {
        eprintln!("✗ cannot write {}: {e}", out_path.display());
        std::process::exit(1);
    }
    println!(
        "✓ extracted {} units, {} target signatures, {} API-surface entries ({} public methods, {} dunders, {} functions) -> {}",
        manifest.units.len(), manifest.functions.len(), manifest.api_surface_stats.total_entries,
        manifest.api_surface_stats.public_methods, manifest.api_surface_stats.dunder_methods,
        manifest.api_surface_stats.public_functions, out_path.display()
    );
    println!("  definitions fingerprint: {}", manifest.snapshot.definitions_fingerprint_fnv1a64);
    println!("  .git history present: {}", manifest.snapshot.git_history_present);
}
