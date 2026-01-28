# 🦿 RoboCup 로봇 축구 프레임워크

## 하드웨어 비종속 시스템 명세

### (코드 생성 LLM을 위한 공식 스펙)

---

## 1. 본 명세의 목적

본 문서는 기존 RoboCup 시스템으로부터 추출한
**하드웨어 비종속(robot hardware-agnostic) 로봇 축구 프레임워크**를 정의한다.

이 명세의 목표는 **코드 생성 LLM**이 다음을 수행할 수 있도록 하는 것이다.

* 시스템 동작 구조를 이해할 수 있을 것
* **다른 로봇 플랫폼**에 맞게 재구현할 수 있을 것
* **행동 로직과 팀 전략을 유지**할 수 있을 것
* **하드웨어 및 센서 의존 계층만 교체**할 수 있을 것

---

## 2. 핵심 설계 원칙

> **행동 로직은 하드웨어에 의존해서는 안 된다.**
> 하드웨어 차이는 반드시 명확하게 정의된 인터페이스 뒤로 격리되어야 한다.

본 시스템은 계층적으로 엄격히 분리되어 있다.

---

## 3. 시스템 아키텍처 개요

```text
+----------------------+
|   Behavior Tree      |  ← 판단 & 전략 (재사용)
|   (brain_tree)       |
+----------------------+
            |
            v
+----------------------+
|   World Model        |  ← 통합 인지 상태 (재사용)
|   (brain_data)       |
+----------------------+
            |
            v
+----------------------+       +----------------------+
|   Vision System      |       |   Localization       |
|   (로봇 의존)        |       |   (로봇 의존)        |
+----------------------+       +----------------------+
            |
            v
+----------------------+
|   Robot Client       |  ← 구동 & 제어 (재작성)
|   (하드웨어 어댑터)  |
+----------------------+
```

---

## 4. 필수 계층별 책임 정의

### 4.1 Behavior Tree 계층 (`brain_tree`)

**책임**

* 로봇의 행동 결정 (이동, 추격, 킥, 패스, 수비 등)
* 팀 플레이 조율
* 센서 또는 모터에 직접 접근해서는 안 됨

**입력**

* World Model (공, 로봇 위치, 팀원 상태)

**출력**

* `RobotClient`를 통한 고수준 명령

**상태**

* 최소 수정 또는 무수정 재사용 대상

---

### 4.2 World Model 계층 (`brain_data`)

**책임**

* 통합된 인지(perception) 결과 저장
* 의사결정을 위한 단일 진실 소스(Single Source of Truth) 제공

**이 계층은 필수 데이터 계약(DATA CONTRACT)을 정의한다.**

---

## 5. World Model 데이터 계약 (필수)

어떤 로봇 구현이든 **아래 필드는 반드시 제공되어야 한다.**

---

### 5.1 공(Ball) 상태

```cpp
struct Ball {
  bool detected;
  double range;           // 로봇 기준 거리 (미터)
  double yawToRobot;      // 로봇 기준 각도 (라디안)
  Pose2D posToRobot;      // 로봇 좌표계 (x,y)
  Pose2D posToField;      // 필드 좌표계 (x,y)
  TimeStamp timePoint;
};
```

---

### 5.2 로봇 자세(Robot Pose)

```cpp
struct RobotPose {
  double x;       // 필드 좌표계
  double y;
  double theta;   // 방향
};
```

---

### 5.3 팀원 상태 (다중 로봇 협업)

```cpp
struct TeamMateStatus {
  bool isAlive;
  bool isLead;           // 주 공격수 여부
  string role;           // striker / assist / goalie
  Pose2D robotPoseToField;
};
```

---

### 5.4 게임 상태 플래그 (최소 구성)

```cpp
struct GameState {
  bool ball_location_known;
  bool tm_ball_pos_reliable;
  bool is_kickoff;
  bool is_under_penalty;
};
```

---

## 6. Vision 시스템 명세 (로봇 의존)

### 책임

* 공, 골대, 팀원 인식
* 상대적 또는 절대적 위치 추정

### 출력 요구사항

Vision 시스템은 **World Model만 갱신해야 한다.**

```text
Vision 시스템은 다음을 사용할 수 있다:
- YOLO
- 전통적 영상 처리
- Depth 카메라
- 외부 센서

Behavior Tree는 인지 방식에 대해 알 필요가 없다.
```

---

## 7. Localization 시스템 명세 (로봇 의존)

### 책임

* 로봇의 위치 추정
* 선택적으로 팀원 위치 추정

### 최소 요구사항

절대 좌표 기반 필드 위치 추정이 불가능한 경우:

* 상대 위치 기반 판단 허용
* 공까지의 거리 기반으로 주 공격수 판단 가능

---

## 8. Robot Client 인터페이스 (필수)

Behavior Tree는 **반드시 이 인터페이스만을 통해서** 로봇을 제어해야 한다.

---

### 8.1 이동 제어 API

```cpp
class RobotClient {
public:
  void setVelocity(double vx, double vy, double vtheta);
  void moveHead(double pitch, double yaw);
  void crabWalk(double angle, double speed);
  void kick();              // 또는 이에 상응하는 공 접촉 동작
};
```

---

### 설계 규칙

* 함수 시그니처는 반드시 유지되어야 함
* 내부 구현은 로봇마다 달라도 무방

예시:

* 바퀴형 로봇 → `vy` 무시 가능
* 고정 카메라 로봇 → `moveHead` 무시 가능

---

## 9. Behavior Tree의 고수준 책임

Behavior Tree 노드는 World Model을 기반으로 행동을 결정한다.

### 주요 판단 항목

* 공 탐색
* 공 추격
* 방향 정렬
* 킥 또는 패스
* 팀원 보조
* 골 수비

---

### 주 공격수 판단 로직 (단순화)

```text
IF 팀원이 공에 더 가깝다면
  THEN 보조 역할
ELSE
  추격 / 킥 수행
```

---

## 10. 킥(Kick) 의미 정의 (중요)

### 킥은 항상 슈팅을 의미하지 않는다

킥의 의미는 상황에 따라 달라진다.

| 상황    | 의미        |
| ----- | --------- |
| 슈팅 가능 | 상대 골대로 슈팅 |
| 각도 불리 | 크로스 / 패스  |
| 수비 상황 | 공 클리어     |
| 킥 불가  | 밀기 또는 드리블 |

Behavior Tree는 다음을 설정한다.

```cpp
brain->data->kickType = shoot | cross | block
brain->data->kickDir  = angle
```

---

## 11. 다중 로봇 협업 모델

### 핵심 원칙

> 각 로봇은 완전 자율적으로 동작한다
> 통신은 협업을 개선하기 위한 보조 수단일 뿐이다

---

### 통신 데이터 (최소)

```cpp
robotPose
ballPos (optional)
isLead
role
alive
```

---

### 장애 대응

* 통신 실패 시에도 로봇은 단독으로 동작해야 한다

---

## 12. 포팅 전략 (필수 순서)

1. 대상 로봇의 하드웨어 능력 정의
2. RobotClient 구현
3. Vision → World Model 연동
4. Localization → World Model 연동
5. Behavior Tree 통합
6. 단일 로봇 테스트
7. 다중 로봇 테스트

---

## 13. 금지 사항

❌ Behavior Tree에 하드웨어 로직을 포함하지 말 것
❌ 하드웨어 한계에 맞추기 위해 판단 로직을 수정하지 말 것
❌ 완벽한 Localization을 가정하지 말 것

---

## 14. LLM이 생성해야 할 것

이 명세를 입력으로 받은 LLM은 다음을 생성해야 한다.

* 로봇 의존 `RobotClient`
* World Model을 채우는 Vision 파이프라인
* 행동 로직은 수정 없이 재사용
* 팀 협업 로직 유지

---

## 15. 최종 지침

> **World Model이 정확하다면
> Behavior Tree는 올바른 행동을 생성한다.**

---

## 명세 종료

---

### 선택적 다음 단계 (요청 시)

* **ROS2 패키지 템플릿 생성**
* **단일 로봇 최소 MVP 생성**
* **시뮬레이션 전용 버전 생성**
* **저가형 로봇 대응 버전 생성**