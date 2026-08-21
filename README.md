# crap4cpp

CRAP metric for **C++** projects.

Install:
```bash
python -m pip install git+https://github.com/lukasa1993/crap4cpp.git
```

Use LCOV output from GCC/gcov/lcov or Clang/LLVM:
```bash
crap4cpp --no-test --coverage target/coverage/lcov.info --fail-over 6
```

Formula: `CRAP = CC² × (1 - coverage)³ + CC`.
