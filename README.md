# Tiny Git — 간단한 Git 버전 관리 시스템

Python으로 Git의 기본 동작을 구현하는 프로젝트입니다.

커밋을 생성하고, 브랜치를 관리하며, 커밋 간의 관계를 그래프로 표현합니다. `LOG` 명령에서는 **DAG(방향 비순환 그래프)**와 **위상 정렬(Topological Sort)**을 이용해 부모 커밋이 자식 커밋보다 먼저 출력되도록 구현했습니다.

## 1. 현재 구현 범위

| 기능             | 설명                             | 상태   |
| ---------------- | -------------------------------- | ------ |
| INIT             | 저장소 초기화 및 사용자 등록     | 구현   |
| COMMIT           | 새 커밋 생성 및 부모 연결        | 구현   |
| BRANCH           | 현재 커밋을 가리키는 브랜치 생성 | 구현   |
| SWITCH           | 현재 브랜치 변경                 | 구현   |
| LOG              | 전체 커밋 위상 정렬 및 정보 출력 | 구현   |
| PATH / ANCESTORS | 커밋 경로 및 조상 탐색           | 미구현 |
| SEARCH / SORT    | 커밋 검색 및 정렬                | 미구현 |
| REPL             | 명령어 기반 인터페이스           | 미구현 |

현재는 구현한 메서드들을 `main.py`에서 직접 호출해 테스트하는 단계입니다.

## 2. 프로젝트 구조

```text
b5-2/
├── main.py          # Repository 생성 및 기능 테스트
├── models.py        # Commit 데이터 모델
├── repository.py    # 저장소 및 Git 명령 구현
└── README.md        # 프로젝트 설명
```

### models.py — Commit

하나의 커밋이 가지는 정보를 정의합니다.

```python
@dataclass
class Commit:
    hash: str
    message: str
    author: str
    timestamp: datetime
    parents: list[str] = field(default_factory=list)
```

- `hash`: 커밋 식별자 (예: c001)
- `message`: 커밋 메시지
- `author`: 작성자
- `timestamp`: 생성 시각
- `parents`: 부모 커밋의 해시 목록

`parents`를 리스트로 정의한 이유는 하나의 커밋이 여러 부모를 가질 수 있는 구조를 표현하기 위해서입니다. 현재 구현에서는 일반 커밋의 부모가 최대 하나입니다.

### repository.py — Repository

커밋과 브랜치를 저장하고 관리하는 클래스입니다.

```python
self.commits = {}           # 해시 → Commit 객체
self.branches = {}          # 브랜치 이름 → 최신 커밋 해시
self.current_branch = None  # 현재 브랜치
self.current_user = None    # 현재 사용자
self.initialized = False    # 초기화 여부
self.commit_counter = 0     # 커밋 번호
```

커밋과 브랜치를 딕셔너리(`dict`)로 관리해 해시 또는 브랜치 이름으로 빠르게 조회할 수 있도록 했습니다.

## 3. 함수별 역할과 관계

### INIT — 저장소 초기화

`init(user_name)`

1. 이미 초기화된 저장소인지 검사합니다.
2. 사용자 이름이 비어 있는지 검사합니다.
3. 커밋 저장소를 초기화합니다.
4. `main` 브랜치를 생성하고 현재 브랜치로 설정합니다.
5. 사용자, 초기화 상태, 커밋 카운터를 설정합니다.

초기 상태:

```python
commits = {}
branches = {"main": None}
current_branch = "main"
```

`None`은 아직 해당 브랜치에 커밋이 없다는 뜻입니다.

### COMMIT — 커밋 생성

`commit(message)`는 다른 메서드들과 협력하여 커밋을 생성합니다.

```text
commit(message)
    │
    ├── 현재 브랜치의 최신 커밋 조회
    │       └── 부모 해시 결정
    │
    ├── generate_commit_hash()
    │       └── 새 해시 발급 (c001, c002, ...)
    │
    ├── Commit(...)
    │       └── 커밋 객체 생성
    │
    ├── add_commit(new_commit)
    │       └── commits 딕셔너리에 저장
    │
    └── branches[current_branch] = new_hash
            └── 브랜치가 새 커밋을 가리키도록 변경
```

관련 메서드:

- `generate_commit_hash()`: 카운터를 증가시키고 새 해시를 생성
- `add_commit()`: 해시 중복을 검사한 뒤 커밋 저장
- `get_commit()`: 커밋 해시로 저장된 객체를 조회

커밋을 생성할 때 이전 커밋을 부모로 연결하므로 커밋 이력을 추적할 수 있습니다.

### BRANCH — 브랜치 생성

`branch(branch_name)`

현재 브랜치가 가리키는 커밋 해시를 새로운 브랜치에도 저장합니다.

```text
main ───────┐
            ▼
           c002
            ▲
feature ────┘
```

브랜치를 생성하는 것만으로 새로운 커밋이 만들어지지는 않습니다.

### SWITCH — 브랜치 전환

`switch(branch_name)`

존재하는 브랜치인지 확인한 후 `current_branch` 값을 변경합니다.

이후 `commit()`을 실행하면 전환한 브랜치의 최신 커밋을 부모로 사용합니다.

예를 들어:

```text
c001 → c002 ──→ c003 (feature)
          │
          └────→ c004 (main)
```

두 브랜치는 `c002`까지의 이력을 공유하지만 이후 서로 다른 커밋을 가질 수 있습니다.

## 4. DAG란?

**DAG(Directed Acyclic Graph)**는 방향이 있고 순환하지 않는 그래프입니다.

- Directed(방향): 노드 간 연결에 방향이 있음
- Acyclic(비순환): 연결을 따라 이동해 출발 노드로 다시 돌아오는 순환이 없음
- Graph(그래프): 노드와 간선으로 이루어진 자료구조

Mini Git에서 노드는 `Commit`, 간선은 커밋 사이의 부모·자식 관계입니다.

실제 커밋 객체는 자식이 부모를 가리키는 `parents` 정보를 저장합니다. `LOG`에서는 위상 정렬을 위해 이 관계를 부모 → 자식 방향으로 변환합니다.

브랜치가 분기되더라도 커밋 그래프에 순환이 생기지 않아야 합니다.

## 5. LOG — 위상 정렬

`log()`는 커밋 간의 관계를 분석해 부모가 자식보다 먼저 출력되는 순서를 생성합니다.

사용 알고리즘은 **Kahn 알고리즘**입니다.

### 5.1 필요한 자료구조

```python
indegree = {}  # 각 커밋의 남은 부모 수
children = {}  # 부모 해시 → 자식 해시 목록
queue = deque()
result = []
```

`indegree`는 처음에 각 커밋의 부모 수로 초기화됩니다.

`children`은 각 커밋의 `parents`를 순회해 역방향 관계로 생성합니다.

예시:

```python
indegree = {
    "c001": 0,
    "c002": 1,
    "c003": 1,
    "c004": 1
}

children = {
    "c001": ["c002"],
    "c002": ["c003", "c004"],
    "c003": [],
    "c004": []
}
```

### 5.2 Kahn 알고리즘의 실행 과정

1. `indegree`가 0인 커밋들을 큐에 추가합니다.
2. 큐에서 커밋 하나를 꺼내 결과 리스트에 추가합니다.
3. 해당 커밋의 모든 자식의 `indegree`를 1씩 감소시킵니다.
4. `indegree`가 0이 된 자식을 큐에 추가합니다.
5. 큐가 빌 때까지 반복합니다.

핵심 코드:

```python
while queue:
    current_hash = queue.popleft()
    result.append(current_hash)

    for child_hash in children[current_hash]:
        indegree[child_hash] -= 1

        if indegree[child_hash] == 0:
            queue.append(child_hash)
```

**핵심 원리:** 부모 커밋의 처리가 끝날 때마다 자식 커밋의 남은 부모 수가 감소합니다. 모든 부모가 처리된 커밋만 큐에 들어가기 때문에 부모가 자식보다 먼저 출력됩니다.

서로 부모·자식 관계가 없는 커밋끼리는 출력 순서가 달라도 올바른 위상 정렬입니다.

### 5.3 출력

정렬 결과에 저장된 해시로 커밋 객체를 조회해 다음 정보를 출력합니다.

- 커밋 해시
- 작성자
- 생성 시각
- 해당 커밋을 가리키는 브랜치 이름
- 커밋 메시지

브랜치 이름은 해당 브랜치가 현재 가리키는 커밋에 표시합니다.

## 6. 왜 부모와 자식을 모두 저장하지 않았는가?

현재 구현에서는 `Commit.parents`를 기준 데이터로 사용하고 `LOG` 실행 시 `children`을 계산합니다.

부모와 자식 관계를 모두 영구적으로 저장하면 조회는 편리하지만, 커밋을 추가하거나 변경할 때 양쪽 정보를 일관되게 관리해야 합니다.

따라서 현재 구조에서는 **관계 정보의 중복 저장을 줄이고 필요할 때 파생 데이터를 생성**하는 방식을 선택했습니다.

이는 조회 비용과 데이터 관리 복잡도 사이의 트레이드오프입니다.

## 7. 시간복잡도

| 작업             | 시간복잡도 |
| ---------------- | ---------- |
| 커밋 해시 조회   | 평균 O(1)  |
| 브랜치 이름 조회 | 평균 O(1)  |
| COMMIT 저장      | 평균 O(1)  |
| Kahn 위상 정렬   | O(V + E)   |

- `V`: 전체 커밋 수
- `E`: 커밋 간 부모·자식 연결 수

`LOG`의 그래프 구성과 위상 정렬 자체는 O(V + E)입니다. 현재 상세 출력 과정에서는 각 커밋마다 모든 브랜치를 확인하므로 전체 `log()` 실행 비용에는 O(V × B)가 추가됩니다. 여기서 `B`는 브랜치 수입니다.

## 8. 실행 예시

`main.py`에서 다음처럼 메서드를 직접 호출해 확인할 수 있습니다.

```python
from repository import Repository

repo = Repository()
repo.init("Alice")

repo.commit("Initial commit")
repo.commit("Add login")

repo.branch("feature")
repo.switch("feature")
repo.commit("Feature work")

repo.switch("main")
repo.commit("Fix bug")

repo.log()
```

실행:

```bash
python3 main.py
```

예상 결과는 `c001`, `c002`가 먼저 출력되고, 이후 `c003`, `c004`가 출력되는 형태입니다.

## 9. 예외 처리

현재 구현은 다음 조건을 검사합니다.

- 저장소를 초기화하지 않고 명령을 실행하는 경우
- 저장소를 중복 초기화하는 경우
- 빈 사용자 이름, 커밋 메시지, 브랜치 이름
- 중복된 커밋 해시 또는 브랜치 이름
- 존재하지 않는 브랜치로 전환하는 경우

`LOG`에서는 잘못된 부모 참조와 위상 정렬 미완료 상태를 검증하도록 보완할 수 있습니다.

## 10. 현재까지 학습한 핵심 개념

- **클래스와 객체:** `Repository`가 저장소를 관리하고 `Commit`이 커밋 데이터를 표현
- **딕셔너리:** 커밋과 브랜치를 키를 통해 조회
- **리스트:** 한 커밋의 부모 또는 자식 목록 표현
- **DAG:** 커밋 간의 방향성 있는 비순환 관계
- **진입 차수(indegree):** 아직 처리되지 않은 부모의 수
- **큐(queue):** 먼저 들어온 요소를 먼저 처리하는 FIFO 자료구조
- **위상 정렬:** 의존 관계를 지키면서 노드를 순서대로 나열하는 알고리즘
- **데이터 일관성:** 중복된 관계 정보를 관리할 때 고려해야 하는 설계 요소

---

### 진행 상태

현재 문서는 `INIT`, `COMMIT`, `BRANCH`, `SWITCH`, `LOG` 구현까지를 다룹니다.

추후 필수 기능인 `PATH`, `ANCESTORS`, `SEARCH`, 정렬, REPL 등을 구현한 후 문서를 확장할 예정입니다. 보너스 과제는 범위에서 제외합니다.
