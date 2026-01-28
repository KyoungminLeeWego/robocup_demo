# 🦿 RoboCup Robot Soccer Framework

## Hardware-Agnostic System Specification (for Code Generation LLM)

---

## 1. Purpose of This Specification

This document defines a **hardware-agnostic robot soccer framework** extracted from an existing RoboCup system.

The goal is to allow a **code-generation LLM** to:

* Understand how the system works
* Re-implement it for **a different robot**
* Preserve **behavior logic and team strategy**
* Replace only **hardware- and sensor-dependent layers**

---

## 2. Core Design Principle

> **Behavior logic must not depend on hardware.**
> Hardware differences must be isolated behind well-defined interfaces.

The system is strictly divided into layers.

---

## 3. System Architecture Overview

```text
+----------------------+
|   Behavior Tree      |  ← Decision & Strategy (REUSE)
|   (brain_tree)       |
+----------------------+
            |
            v
+----------------------+
|   World Model        |  ← Unified perception state (REUSE)
|   (brain_data)       |
+----------------------+
            |
            v
+----------------------+       +----------------------+
|   Vision System      |       |   Localization       |
|   (robot-specific)   |       |   (robot-specific)   |
+----------------------+       +----------------------+
            |
            v
+----------------------+
|   Robot Client       |  ← Motion & Actuation (REWRITE)
|   (hardware adapter) |
+----------------------+
```

---

## 4. Mandatory Layer Responsibilities

### 4.1 Behavior Tree Layer (`brain_tree`)

**Responsibility**

* Decide robot actions (move, chase, kick, assist, defend)
* Coordinate team play
* Must NOT access sensors or motors directly

**Input**

* World Model (ball, robot pose, teammates)

**Output**

* High-level commands via `RobotClient`

**Status**

* Must be reused with minimal or no modification

---

### 4.2 World Model Layer (`brain_data`)

**Responsibility**

* Store unified perception results
* Provide a single source of truth for decision-making

**This layer defines the REQUIRED DATA CONTRACT**

---

## 5. World Model Data Contract (REQUIRED)

Any robot implementation **MUST provide the following fields**.

### 5.1 Ball State

```cpp
struct Ball {
  bool detected;
  double range;           // distance to robot (meters)
  double yawToRobot;      // angle relative to robot (radians)
  Pose2D posToRobot;      // (x,y) in robot frame
  Pose2D posToField;      // (x,y) in field frame
  TimeStamp timePoint;
};
```

---

### 5.2 Robot Pose

```cpp
struct RobotPose {
  double x;       // field frame
  double y;
  double theta;   // orientation
};
```

---

### 5.3 Team Mate Status (Multi-Robot Coordination)

```cpp
struct TeamMateStatus {
  bool isAlive;
  bool isLead;           // whether this robot is primary striker
  string role;           // striker / assist / goalie
  Pose2D robotPoseToField;
};
```

---

### 5.4 Game State Flags (Minimal)

```cpp
struct GameState {
  bool ball_location_known;
  bool tm_ball_pos_reliable;
  bool is_kickoff;
  bool is_under_penalty;
};
```

---

## 6. Vision System Specification (Robot-Specific)

### Responsibility

* Detect ball, goalposts, teammates
* Estimate relative and/or absolute positions

### Output Requirements

Vision system must populate **World Model fields only**.

```text
Vision system MAY use:
- YOLO
- Classical vision
- Depth camera
- External sensors

Behavior Tree does NOT care how perception is done.
```

---

## 7. Localization System Specification (Robot-Specific)

### Responsibility

* Estimate robot pose
* Optionally estimate teammate poses

### Minimum Requirement

If absolute field localization is unavailable:

* Relative positioning is acceptable
* Lead decision may be based on ball distance

---

## 8. Robot Client Interface (MANDATORY)

The Behavior Tree communicates ONLY through this interface.

### 8.1 Motion Control API

```cpp
class RobotClient {
public:
  void setVelocity(double vx, double vy, double vtheta);
  void moveHead(double pitch, double yaw);
  void crabWalk(double angle, double speed);
  void kick();              // or equivalent ball interaction
};
```

### Design Rule

* Function signatures MUST be preserved
* Internal implementation can vary by robot

Examples:

* Wheeled robot → ignore `vy`
* Fixed camera robot → ignore `moveHead`

---

## 9. Behavior Tree Responsibilities (High-Level)

Behavior Tree nodes decide actions based on World Model.

### Key Decisions

* Find ball
* Chase ball
* Adjust orientation
* Kick or pass
* Assist teammate
* Defend goal

### Lead Decision Logic (Simplified)

```text
IF teammate closer to ball
  THEN assist
ELSE
  chase / kick
```

---

## 10. Kick Semantics (IMPORTANT)

### Kick does NOT always mean shooting

Kick behavior depends on context:

| Situation  | Meaning                |
| ---------- | ---------------------- |
| Clear shot | Shoot to opponent goal |
| Bad angle  | Cross / pass           |
| Defense    | Clear ball             |
| No kicker  | Push or dribble        |

Behavior Tree sets:

```cpp
brain->data->kickType = shoot | cross | block
brain->data->kickDir  = angle
```

---

## 11. Multi-Robot Coordination Model

### Key Principle

> Each robot is autonomous
> Communication only improves coordination

### Communication Data (Minimal)

```cpp
robotPose
ballPos (optional)
isLead
role
alive
```

### Failure Handling

* Robot must operate alone if communication fails

---

## 12. Porting Strategy (MANDATORY ORDER)

1. Define target robot capabilities
2. Implement RobotClient
3. Implement Vision → World Model
4. Implement Localization → World Model
5. Integrate Behavior Tree
6. Test single robot
7. Test multi-robot

---

## 13. What MUST NOT Be Done

❌ Do NOT embed hardware logic in Behavior Tree
❌ Do NOT modify decision logic to match hardware
❌ Do NOT assume perfect localization

---

## 14. What the LLM Should Generate

When given this specification, the LLM should:

* Generate a robot-specific `RobotClient`
* Generate a vision pipeline that fills World Model
* Reuse behavior logic unchanged
* Maintain team coordination logic

---

## 15. Final Guiding Rule

> **If the World Model is correct,
> the Behavior Tree will produce correct behavior.**

---

## END OF SPECIFICATION

---

### Optional Next Steps (if requested)

* Generate a **ROS2 package template**
* Generate a **minimal single-robot MVP**
* Generate **simulation-only version**
* Generate **low-cost robot adaptation**
