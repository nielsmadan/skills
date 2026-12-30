# Framework Detection & Terminology

## Framework Detection

Check for the following config patterns to detect the project's test framework:

- `jest.config.*`, `package.json` with jest → Jest
- `vitest.config.*` → Vitest
- `pytest.ini`, `pyproject.toml` with pytest → pytest
- `tests/test_*.py` without pytest config → Python `unittest`
- `*_test.go` files → Go testing
- `*_test.dart` files → Flutter test
- `.rspec`, `Gemfile` with rspec → RSpec
- `Cargo.toml` with `[dev-dependencies]` → Rust `#[test]`
- `*.test.tsx` or `*.spec.tsx` with `@testing-library/react` in package.json → React Testing Library
- `phpunit.xml` → PHPUnit

---

## Framework Terminology Mapping

When assessing, reviewing, generating, or thinning tests, translate concepts to the detected framework:

| Concept | Jest/Vitest | pytest | Python `unittest` | Go testing | Flutter test |
|---------|-------------|--------|-------------------|------------|--------------|
| Test suite grouping | `describe()` | class or module | `class ...Test(unittest.TestCase)` | `func Test...` prefix | `group()` |
| Individual test | `it()` / `test()` | `def test_...()` | `def test_...(self)` | `func Test...(t *testing.T)` | `test()` / `testWidgets()` |
| Parameterized cases | `test.each([...])` | `@pytest.mark.parametrize` | generated `test_<case>` methods (see note) | table + `t.Run(tc.name, ...)` | loop with named `test(...)` |
| Setup (per-test) | `beforeEach()` | `setup_method` / fixture | `setUp()` / `addCleanup()` | `t.Cleanup()` or helper | `setUp()` |
| Setup (per-suite) | `beforeAll()` | `setUpClass` / session fixture | `setUpClass()` | `TestMain()` | `setUpAll()` |
| Mocking | `jest.mock()` / `vi.mock()` | `unittest.mock.patch` | `unittest.mock.patch` | interface + stub struct | `mockito` package |
| Assertion | `expect(x).toBe(y)` | `assert x == y` | `self.assertEqual(x, y)` | `if got != want { t.Errorf() }` | `expect(x, equals(y))` |
| Async test | `async/await` | `@pytest.mark.asyncio` | `IsolatedAsyncioTestCase` | `t.Run` with goroutines | `async` test + `pump()` |
| Skip test | `it.skip()` | `@pytest.mark.skip` | `@unittest.skip` | `t.Skip()` | `skip()` |
| Per-test timings | `--verbose` (per-test ms) | `--durations=20` | `--durations=20` (Python 3.12+) | `go test -v` | `--reporter expanded` |

**Note on Python `unittest` parameterized cases:** Ordinary `unittest` output reports passing `with self.subTest(...)` iterations as a single test (only failing subtests print separately). To name and report each case on its own in `unittest`, attach distinct `test_<case>` methods to the `TestCase` class from a table (e.g., via a small helper or `setattr` loop binding each case's name and inputs, or a decorator such as `parameterized.expand`) — or run the suite under `pytest` with `@pytest.mark.parametrize`.

Use this table to adapt all examples and checklists in the skill. Code examples in the skill use JavaScript/Jest syntax as a reference; translate idioms to the detected framework.
