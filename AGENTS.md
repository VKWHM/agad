# Working on AGAD

Maintain a harness-independent core. Keep provider model IDs, harness APIs and execution-framework assumptions inside dedicated integration directories. The harness-independent core must never import them. Ask material policy choices directly in the active conversation before applying them. Record the answers afterward; never publish an unresolved decision list as a substitute for asking.

Preserve the explicit workflow and human authority. Business Reviewer is not a code reviewer. Unknown business meaning must remain unknown until resolved or explicitly excluded by the developer.

When changing governance, keep the specification, reference checker and worked example consistent. Validate the worked record with `python3 tools/validate.py examples/accepted.toml`.

Do not claim the reference checker enforces agent tool permissions or authenticates approvals. It validates record consistency. Describe integration guards separately, including their limits.
