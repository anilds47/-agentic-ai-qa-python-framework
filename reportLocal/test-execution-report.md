# Test Execution Report

## Summary

The full pytest suite was executed on 2026-12-15 at 10:06:40 +05:30.
The run collected 60 tests: 59 passed and 1 failed. The observed pass rate was
98.33%, with a total duration of 19.909 seconds.

## Measured Counts

| Metric | Count |
| --- | ---: |
| Total tests | 60 |
| Passed | 59 |
| Failed | 1 |
| Errors | 0 |
| Skipped | 0 |
| Pass rate | 98.33% |
| Duration | 19.909 seconds |

## Requirement Status

Requirement status cannot be calculated because no requirement IDs or
requirement-to-test mapping were provided or found in the execution evidence.
Consequently, covered, unexecuted and blocked requirements are not identified.

## Failed Tests

| Test | Observed Failure |
| --- | --- |
| `tests.ui.test_login::test_empty_password` | Assertion mismatch: the test expected a regex matching `Your (?:usernam|passwor) is invalid!`, but the page returned `Your password is invalid!`. |

The failure is an observed test assertion mismatch. The evidence does not
establish whether the product behavior or the test expectation is incorrect.

## Blocked Tests

No blocked tests were observed in the JUnit execution record.

## Evidence Links

- [JUnit execution record](./execution.xml)
- [Generated HTML execution dashboard](./execution-report.html)
- [Failed test source](../tests/ui/test_login.py)

## Limitations

- No requirement-to-test mapping was available.
- No verified defect records were available.
- The current run did not generate an Allure result directory, so its
  screenshot attachment was not included in the report evidence.
- This report measures test execution only; it does not establish product
  acceptance.

## Risks

- The empty-password login behavior remains unverified because the assertion
  failed.
- Requirement coverage and unexecuted requirements cannot be quantified.
- The failure's owner—product behavior or test expectation—is unresolved.

## Recommendations

1. Review `LoginLocators.ERROR_MESSAGE1` and the observed page text.
2. Confirm the intended empty-password validation requirement.
3. Run the focused login test after correcting the test expectation or product
   behavior.
4. Rerun the full suite and regenerate this report.
5. Add requirement IDs and a requirement-to-test mapping to enable traceability
   reporting.
