---
description: "small edit"
tags: [no-trigger]
max_turns: 6
timeout_seconds: 240
allowed_tools: [Skill, Read, Glob, Grep]
---

Rename the variable `usr` to `user` in this snippet and nothing else:

```js
const usr = await getUser(id);
console.log(usr.email);
```
