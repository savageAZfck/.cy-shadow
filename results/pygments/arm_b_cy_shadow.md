# Arm B — cy-shadow verified findings for pygments

- Snapshot T0: `94ac46c2b2635f3793054c34dc7d0c726a927e12` (2024-12-25T12:23:25+08:00)
- Oracle: `src/pygments_shadow.cy` — check pass, revcheck tol 0 max_diff 0.000000 pass
- API surface entries extracted: 1566
- Total inputs: 50000
- Divergent inputs: 1718
- Unique minimized findings: 1
- Fuzzer wall-clock: 0.922 s
- Incremental wall-clock: 0.929 s
- CPU seconds (user+sys): 0.95
- External API spend: $0.00

## B-01 — get_choice_opt validation/normcase mismatch

- Root key: `op3|status`
- Input: `3,0,0,0,0,0,-1`
- Legacy output: `status=err:AttributeError value=`
- Shadow .cy oracle output: `status=err:OptionError value=`
- Violated invariant: get_choice_opt must normalize by case when requested and raise OptionError for invalid values.
- Reproducer: `reproducers/pygments_B-01.py` (sha256 `137813e8913c88e3adab890f7c8be144c3c148d0012ba1c7daedb0b06d3db8d6`, verified true)
- Trigger count: 1718

