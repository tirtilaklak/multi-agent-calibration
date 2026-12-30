# From an aggregate bound to an exact count

Feed src/trace.py a UTF-8 JSON object per line, with string run, domain and case identifiers, nonnegative integer round and set_size, and a boolean unanimous. Use pseudonyms. For each triple, supply every round from zero through --last. Input may be out of order. Duplicates, missing rounds and invalid types fail. This tool is for offline, fully continued traces.

The output records the first singleton or an empty cell, whether the final unanimous set contains multiple options, and whether those two events overlap. Its action column distinguishes an earlier closure, a last-round resolution, ordinary review and a final anomaly. It treats an intermediate empty prediction set as unresolved. A system that escalates at the first empty set needs a different policy.

Do not run continued evaluations in a live workflow that would repeat actions. A case closed before the end generally lacks future outputs. The program refuses to guess them. Keep the actual release time, answer, version and receiving party separately. If the answer changes, retain both versions, the reopening reason, the correction and any review outcome. Compute accuracy by separately grading each answer against the applicable reference.

The demo records are illustrations. For a witnessed run report the cross-count of final flags with prior closure, split by subject and final grade. To assess corrections, also record the initial answer's grade, its delivery and what a reviewer changed. Keep raw traces private unless disclosure is permitted.
