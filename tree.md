```mermaid
graph TD
    root["CamFindAndTrackBall"]
    style root fill:#c8e6c9
    node1["Sequence\nroot"]
    style node1 fill:#e1f5ff
    root --> node1
    node2{IfThenElse}
    style node2 fill:#ffe1e1
    node1 --> node2
    node3{ScriptCondition\n知道球的位置吗?}
    style node3 fill:#ffe1e1
    node2 --> node3
    node4["Sequence\n[Yes] -> 追踪球并调整位置"]
    style node4 fill:#e1f5ff
    node2 --> node4
    node5["CamTrackBall"]
    node4 --> node5
    node6["Sequence\n[No] -> 寻找之"]
    style node6 fill:#e1f5ff
    node2 --> node6
    node7["CamFindBall"]
    node6 --> node7
```

```bash
ctrl + shift + v
```