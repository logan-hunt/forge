# Test Behavior, Not Implementation

A test is a claim about what the code does for its users: a caller, an end user, or another service. Behavior is what those users can observe through the interface they use. That includes return values, errors, state they can read back, and external effects, such as a request sent, a row written, or a message emitted. Implementation is what they cannot observe: private helpers, internal call order, intermediate data, and which internal collaborator did the work.

Judge each test against two imagined edits:

- **Break the behavior.** Make the code return a wrong value, skip an effect, or do the effect twice. If the test still passes, it proves nothing. The usual causes are:
  - an assertion looser than the contract
  - an expected value computed by the code under test
  - a restated constant or prompt string that never runs the code that reads it
  - an assertion on data that the test built itself
- **Change the internals.** Keep every observable result the same and restructure the code underneath. If the test now fails, it is pinned to the implementation. It will need a rewrite on every refactor and still catches no bug.

Keep a test that catches the first edit and survives the second. Rewrite or delete the rest. To write a test that does both, drive the code through its users' interface with a concrete input. Derive the expected value from the requirement, not from a run of the code. Assert what the contract promises, no less and no more.

The contract decides, not the shape of the assertion. When "an empty cart never charges" is the promise, an assertion that the payment client got no call is behavior. Pair it with a case where the charge happens, so that the test shows it can see a call. The payload that a mocked external service receives is behavior, because that service observes it. A call to an internal helper is implementation, because no user can see it. An empty list is the exact answer when no record matches, and a hollow check when the test only needs some result. An exact error message pins wording that no caller reads. The error type that callers branch on is the contract.

A test can pin an invariant instead of a call, such as a key that must exist in two tables or a compile-time type check. The invariant is the behavior.

## Common low-value tests to avoid

- **Trivial wrappers and boilerplate.** Skip tests for code with no branching logic: unconditional pass-throughs, wrappers that only render or rethrow an error unchanged, and framework context plumbing.
- **Duplicate seam coverage.** Test each behavior once at the highest seam. Do not add a mocked unit mirror when an integration test covers that seam.
- **Mock-echo and fake-logic tests.** Mock only system boundaries, never internal collaborators or auth/validation middleware. Do not assert on behavior implemented inside the mock.
- **Query, styling, and DOM internals.** Test database queries against a test database and assert the returned rows, not ORM query shapes (`where`, `select`, `orderBy`). Do not assert CSS classes in a DOM stub, analytics selectors, raw component internals, or static copy.
- **Vacuous assertions.** Do not rely on checks such as `toBeDefined()` (which passes on `null`) or `toBeTruthy()` when the contract specifies a value or shape.
