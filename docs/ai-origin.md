# AI Origin Metadata

This kit writes `.ai/origin.json` as **minimal provenance** for AI-assisted changes.

Why minimal?
- Prompts can contain sensitive data.
- Storing prompts can introduce privacy/compliance risk.

So by default we store only tool/model/time/user/note.
