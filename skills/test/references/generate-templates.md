# Test Generation Templates & Review Checklist

## What to Generate

> The templates below use Jest syntax for illustration. Adapt structure and syntax to the detected framework using the terminology mapping in `framework-mapping.md`. For example, in pytest use `def test_returns_expected_result():` instead of `it('returns expected result', ...)`.

**For a pure function / logic unit:**
```javascript
describe('{functionName}', () => {
  it.each([
    ['standard input', INPUT_A, EXPECTED_A],
    ['boundary handled in code', INPUT_B, EXPECTED_B],
  ])('returns expected result for %s', (_name, input, expected) => {
    expect(functionName(input)).toBe(expected);
  });

  it('throws on invalid input', () => {
    // Separate test because the assertion differs from the happy path
  });
});
```

**For a component:**
```javascript
describe('{ComponentName}', () => {
  it('renders core state for required props', () => {
    // Happy path
  });

  it('responds to user interaction', () => {
    // Behavior that matters
  });

  it('displays error state', () => {
    // Error handling
  });
});
```

**For a command / service / integration boundary (keep few — guide: one success, one failure):**
```javascript
describe('{EntryPoint}', () => {
  it('returns expected result through the wired boundary', () => {
    // One success path showing parts work together
  });

  it('surfaces boundary failure cleanly', () => {
    // One failure path at the boundary; put detailed cases in unit tests
  });
});
```

**For staged/unpushed/changed code:**
1. Identify what behavior changed (new logic, modified branch, bug fix)
2. Pick the lowest test level that exposes the behavior
3. Check existing tests — extend a parameterized test only if call, setup, and assertion are identical and each case is named and reported separately; otherwise add a separate test
4. Cover only the edge cases the code treats differently

---

## Review Checklist

**Level & Speed:**
- [ ] Each behavior is tested at the lowest level that can expose the bug (no integration test duplicating unit cases)
- [ ] Unit tests start no external programs and use no network, disk, or waiting
- [ ] Logic is separated from I/O so unit tests avoid heavy mocking
- [ ] Integration tests are limited to wiring at boundaries (guide: about one success and one failure per entry point)
- [ ] No tests of dependencies (language, framework, Git, SQLite, third-party libraries)

**Principles:**
- [ ] Tests verify observable behavior, not implementation or internal call order when outcomes can be checked
- [ ] Mocks are limited to external boundaries
- [ ] All tests have meaningful, positive assertions (negative assertions only when absence is the behavior under test)
- [ ] No brittle timing (`setTimeout`, `sleep`)
- [ ] Tests are independent (no shared mutable state or order dependence)
- [ ] Edge cases tested match the cases the code actually treats differently
- [ ] Each test checks one behavior; no "and" in test names; parameterized cases share call/setup/assertion, have no `if`/`switch` in the test body, and name/report each case separately (check above ~15 cases as a guide)
- [ ] Every new test and new parameter row catches a realistic fault in our own code that no other test catches; name the fault, and flag for removal before merge any that has none
- [ ] No constant-restating tests (`expect(MAX_RETRIES).toBe(3)` — flag for removal or replacement, unless the literal is itself a contract no other test checks)
- [ ] No expected values computed with the code under test
- [ ] No non-interacting option-combination matrices
- [ ] No repeated whole-output comparisons across many tests (one is enough; the rest check their own part)

**Flaky Patterns:**
- [ ] No unseeded `Math.random()`
- [ ] No unmocked `new Date()` / wall-clock assumptions
- [ ] No network calls to real services
- [ ] No file system dependencies without cleanup (and none in unit tests)
- [ ] No ambient environment variable assumptions

**Coverage of Behavior That Matters:**
- [ ] The behavior that matters is tested (not every public method or exported component by rote)
- [ ] Unit coverage focuses on our own logic (guide: about 90% on new/changed logic, no 100% target and no hard limits)
- [ ] Error paths and branches the code handles differently are tested

**Pattern Conformance (for `--staged`/`--unpushed`/new tests):**
- [ ] File naming matches project convention
- [ ] Test organization matches existing tests (suite grouping and test naming conventions per framework — see `framework-mapping.md`)
- [ ] Setup/teardown patterns match existing tests (per-test and per-suite setup per framework)
- [ ] Mocking approach consistent with project (dependency injection or framework-specific boundary mocking)
- [ ] Assertion style matches (`expect` vs `assert`, matchers used)
