# Additional check for bracketed case codes

One extended packet failed. On packet 9 of the proposal-visible arm, Terra put square brackets around all 97 case codes. The locked parser rejects every line. Its complete 922-case result in this arm therefore remains unavailable under the plan. The first two packets in both arms are valid.

For a separate check, allow exactly one pair of square brackets around all codes in this one file. Require every entry to pass the original parser after removing the brackets. Keep the raw response and every chosen letter unchanged. Compare accepted codes to the original set and report these results only as a post hoc check. No new answer was requested.
