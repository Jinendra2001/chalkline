---
description: "routine bug fix"
tags: [no-trigger]
max_turns: 6
timeout_seconds: 240
allowed_tools: [Skill, Read, Glob, Grep]
---

This throws KeyError when the dict is empty. Fix it:

```python
def first_name(user):
    return user['name'].split()[0]
```
