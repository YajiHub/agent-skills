# Context tuning

Pi uses a reserve relative to each model's actual context window. The tuning
helper computes the reserve from a verified exact window and desired cap,
never changes model metadata, and preserves unrelated settings. A 400K cap
applies to models larger than 400K; smaller models keep response headroom.
The same per-model override affects that model when used as either parent
or child. Separate role budgets require supported subagent settings.

Before applying, obtain exact model IDs and context windows with the local
Pi model listing. Rounded footer values are not sufficient. Confirm the
installed Pi version supports compaction.modelOverrides. Preview first.

Keep checkpoints in the canonical project plan and local registry before
compaction or provider switch. Do not assume native-provider conversation
history is synchronized with Pi's conversation.

On Pi 1.5.2, a disposable session using an in-process fixture crossed a
4,000-token threshold set by a model override. Pi reported threshold-triggered
compaction at 6,010 tokens and persisted the compaction entry. A new Pi process
reopened the session and recovered the active plan, task IDs and next action
from the checkpoint and registry. The fixture supplied the model responses.

A separate disposable OpenCode Go session with DeepSeek Flash used a
2,000-token override. Pi automatically compacted at 2,746 tokens, persisted
the summary with the synthetic decision identifier, and recovered that
identifier in a fresh Pi process. The live profile's four configured model
overrides each calculate to 400,000 tokens against its cached model windows.
The live probe exercised a temporary profile and a lower threshold. Native
Antigravity and Claude conversations have their own compaction lifecycles.
