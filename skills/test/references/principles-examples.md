# Testing Principles — Code Examples

Code examples for the testing principles. All examples use JavaScript/Jest syntax. Translate idioms to the detected framework using the terminology mapping in `framework-mapping.md`.

---

### 1. Test at the Lowest Level That Exposes the Behavior

```javascript
// BAD: Spins up the HTTP server for every discount edge case
test('POST /checkout rejects negative quantity', async () => { /* full server */ });
test('POST /checkout caps discount at 50%', async () => { /* full server */ });
test('POST /checkout rounds half-cents up', async () => { /* full server */ });

// GOOD: Pure logic cases in unit tests; one success + one failure at the boundary
test('calculateTotal caps discount at 50%', () => {
  expect(calculateTotal(100, { discountPercent: 80 })).toBe(50);
});
test('POST /checkout returns 200 for valid order', async () => { /* integration */ });
test('POST /checkout returns 400 for invalid order', async () => { /* integration */ });
```

---

### 2. Keep Unit Tests Small and Fast

```javascript
// BAD: Unit test spawns a subprocess, writes to disk, and sleeps
test('parses config', async () => {
  fs.writeFileSync('/tmp/cfg.json', '{"port":8080}');
  const out = execFileSync('my-cli', ['--config', '/tmp/cfg.json']);
  await new Promise(r => setTimeout(r, 100));
  expect(out.toString()).toContain('8080');
});

// GOOD: Logic isolated from I/O — fast, in-memory, no mocks or subprocesses
test('parseConfig reads port from JSON text', () => {
  expect(parseConfig('{"port":8080}')).toEqual({ port: 8080 });
});
```

---

### 3. Cover Our Own Logic, Not Dependencies

```javascript
// BAD: Testing the language or database engine instead of our code
test('SQLite enforces UNIQUE constraint on email', async () => { /* tests SQLite */ });
test('Array.prototype.sort sorts numbers', () => { /* tests JS */ });

// GOOD: Test our own decision at the boundary
test('registerUser maps duplicate-email constraint error to ConflictError', async () => {
  await expect(registerUser(repoReturningUniqueError, USER)).rejects.toThrow(ConflictError);
});
```

---

### 4. Test Behavior, Not Implementation

```javascript
// BAD: Breaks on any refactor; asserts internal call order instead of outcome
expect(component.state.internalFlag).toBe(true);
expect(service._privateMethod).toHaveBeenCalled();

// GOOD: Test observable behavior
expect(screen.getByText('Welcome')).toBeVisible();
expect(result.status).toBe('success');
```

---

### 5. Mock Only External Boundaries

```javascript
// BAD: Heavy internal mocking — testing mocks, not real code
jest.mock('./database');
jest.mock('./auth');
jest.mock('./validator');
jest.mock('./logger');

// GOOD: Isolate logic so unit tests need no mocks; mock only external boundaries when needed
jest.mock('./externalPaymentApi');
```

---

### 6. Meaningful Assertions

```javascript
// BAD: Test always passes, or only asserts a vague absence
test('user login', async () => {
  await loginUser('test@example.com');
  // No expect() — proves nothing
});
expect(button).not.toHaveTextContent('Administrator'); // Passes for almost any wrong output

// GOOD: Verify specific positive outcomes
test('user login', async () => {
  const result = await loginUser('test@example.com');
  expect(result.token).toBeDefined();
  expect(result.user.email).toBe('test@example.com');
});
```

---

### 7. No Brittle Timing

```javascript
// BAD: Flaky — depends on wall-clock timing
await doAsyncThing();
await new Promise(r => setTimeout(r, 100));
expect(result).toBe('done');

// GOOD: Wait for the actual condition
await waitFor(() => expect(result).toBe('done'));
```

---

### 8. Independent Tests

```javascript
// BAD: Tests depend on execution order
let sharedState;
test('first', () => { sharedState = setup(); });
test('second', () => { expect(sharedState.value).toBe(1); }); // Fails if run alone

// GOOD: Each test sets up its own state
test('first', () => { const state = setup(); /* ... */ });
test('second', () => { const state = setup(); expect(state.value).toBe(1); });
```

---

### 9. Test Only Edge Cases the Code Treats Differently

```javascript
// BAD: Blanket checklist of edge cases when the function only branches on empty input
test('formats unicode emoji', () => { /* code does not branch on unicode */ });
test('handles MAX_SAFE_INTEGER', () => { /* input is a string */ });

// GOOD: Target the cases the code actually handles differently
test('normalizeSlug returns fallback when input is empty', () => {
  expect(normalizeSlug('')).toBe('untitled');
});
test('normalizeSlug collapses repeated hyphens', () => {
  expect(normalizeSlug('a---b')).toBe('a-b');
});
```

---

### 10. Combine Duplicates Within Clear Bounds

```javascript
// BAD: Multi-behavior test ("and" in name) or branching inside a parameterized test
test('signup creates user and sends welcome email', async () => { /* two behaviors */ });

test.each([
  ['valid', 'a@b.com', false],
  ['invalid', 'bad', true],
])('%s email', (_name, email, shouldThrow) => {
  if (shouldThrow) {
    expect(() => parseEmail(email)).toThrow();
  } else {
    expect(parseEmail(email)).toBe(email);
  }
});

// GOOD: Same call, setup, and assertion → named parameterized cases; different assertion → separate test
test.each([
  ['lowercase', 'user@example.com', 'user@example.com'],
  ['uppercase trimmed', '  USER@Example.com ', 'user@example.com'],
])('normalizeEmail handles %s', (_name, input, expected) => {
  expect(normalizeEmail(input)).toBe(expected);
});

test('normalizeEmail rejects missing @', () => {
  expect(() => normalizeEmail('not-an-email')).toThrow(InvalidEmailError);
});
```

---

### 11. Avoid Low-Signal Patterns

```javascript
// BAD: Computes expected value using the code under test
expect(formatPrice(100)).toBe(formatPrice(100));
expect(total(items)).toBe(items.reduce(priceReducer, 0)); // same logic as production

// BAD: Restates a constant
test('max retries is 3', () => {
  expect(MAX_RETRIES).toBe(3);
});

// BAD: Compares entire rendered output in every test
test('shows discount badge', () => {
  expect(renderReceipt(order)).toMatchSnapshot(); // breaks on unrelated header edits
});

// GOOD: Named constants, concrete expected values, test behavior driven by constants, narrow assertions
const MAX_RETRY_ERROR = new Error('down');

test('gives up after the last retry', async () => {
  const send = jest.fn().mockRejectedValue(MAX_RETRY_ERROR);
  await expect(sendWithRetry(send)).rejects.toThrow('down');
  expect(send).toHaveBeenCalledTimes(MAX_RETRIES + 1);
});

test('shows discount badge when discount applies', () => {
  expect(renderReceipt(discountedOrder)).toContain('20% off');
});
```

---

### 12. Measure First

```bash
# Run with the runner's timing flag before deciding what to optimize or thin
pytest --durations=20
python3 -m unittest --durations=20
go test -v ./...
```
