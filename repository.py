from models import Commit
from datetime import datetime
from collections import deque

class Repository:
    def __init__(self):
        self.commits: dict[str, Commit] = {}
        self.branches: dict[str, str | None] = {}
        self.current_branch: str | None = None
        self.current_user: str | None = None
        self.initialized = False
        self.commit_counter = 0

    def init(self, user_name: str):
        if self.initialized:
            raise ValueError("Repository already initialized")

        if not user_name.strip():
            raise ValueError("Invalid args")

        self.commits.clear()
        self.branches = {"main": None}
        self.current_branch = "main"
        self.current_user = user_name
        self.initialized = True
        self.commit_counter = 0

    def add_commit(self, commit: Commit):
        if commit.hash in self.commits:
            raise ValueError("Duplicate commit hash")

        self.commits[commit.hash] = commit

    def get_commit(self, commit_hash: str):
        return self.commits.get(commit_hash)

    def commit(self, message: str):
        # 초기화 여부 검증력
        if not self.initialized:
            raise ValueError("Repository not initialized")
        # 메시지가 비어 있는지 검증
        if not message.strip():
            raise ValueError("Invalid args")
        # 현재 브렌치의 부모 커밋 해시 조회
        parent_hash = self.branches[self.current_branch]

        # parent_hash를 이용해 parents 리스트 만들기
        parents = []
        if parent_hash is not None:
            parents.append(parent_hash)
        
    
        # generate_commit_hash()로 새ID발급
        new_hash = self.generate_commit_hash()
        # Commit 인스턴스 생성
        new_commit = Commit(
            hash = new_hash,
            message = message,
            author = self.current_user,
            timestamp = datetime.now(),
            parents= parents,
        )

        # add_commit() 메서드를 이용해 new_commit 저장
        self.add_commit(new_commit)

        # 현재 브랜치의 참조를 new_hash로 변경
        self.branches[self.current_branch] = new_hash

        # 생성한 Commit 인스턴스 출력
        print(new_commit)

    def generate_commit_hash(self) -> str:
        self.commit_counter += 1
        return f"c{self.commit_counter:03d}"

    def branch(self, branch_name: str):
        # 초기화 여부 확인
        if not self.initialized:
            raise ValueError("Repository not initialized")

        # 브랜치 이름 검증
        if not branch_name.strip():
            raise ValueError("Invalid args")

        # 중복 브랜치 검사
        if branch_name in self.branches:
            raise ValueError("Branch already exists")

        # 현재 커밋의 해시를 가져오기
        current_hash = self.branches[self.current_branch]

        # 새로운 브랜치 생성
        self.branches[branch_name] = current_hash

        print(f"Created branch: {branch_name}")

    def switch(self, branch_name: str):
        if not self.initialized:
            raise ValueError("Repository not initialized")
        
        if branch_name not in self.branches:
            raise ValueError("Branch not found")

        self.current_branch = branch_name

        print(f"Switched to branch: {branch_name}")

    def log(self):
        if not self.initialized:
            raise ValueError("Repository not initialized")

        # 각 커밋의 진입 차수 저장
        indegree = {}
        queue = deque()
        children = {}
        # 위상 정렬 결과를 담을 리스트
        result = []

        for commit_hash, commit in self.commits.items():
            indegree[commit_hash] = len(commit.parents)

        for commit_hash in self.commits:
            children[commit_hash] = []

        # 부모 -> 자식 관계 저장
        for commit_hash, commit in self.commits.items():
            for parent_hash in commit.parents:
                if parent_hash not in self.commits:
                    raise ValueError("Invalid commit graph")

                children[parent_hash].append(commit_hash)

        # indegree가 0인 커밋들을 큐에 넣기
        for commit_hash, degree in indegree.items():
            if degree == 0:
                queue.append(commit_hash)

        while queue:
            # 큐에서 가장 먼저 들어온 커밋 꺼내기
            current_hash = queue.popleft()
            result.append(current_hash)

            # 현재 커밋의 자식들을 확인
            for child_hash in children[current_hash]:
                indegree[child_hash] -= 1

                # 모든 부모가 처리되었다면 큐에 추가
                if indegree[child_hash] == 0:
                    queue.append(child_hash)

        # 검증
        if len(result) != len(self.commits):
            raise ValueError("Invalid commit graph")

        # 위상 정렬 결과를 이용해 커밋 정보 출력
        for commit_hash in result:
            commit = self.commits[commit_hash]

            # 날짜 형식 변환
            formatted_date = commit.timestamp.strftime(
                "%Y-%m-%d %H:%M:%S"
            )

            # 이 커밋을 가리키는 브랜치 찾기
            branch_names = []

            for branch_name, head_hash in self.branches.items():
                if head_hash == commit_hash:
                    branch_names.append(branch_name)

            # 브랜치 표시 문자열 생성
            branch_label = ""

            if branch_names:
                branch_label = f" [{', '.join(branch_names)}]"

            # 커밋 정보 출력
            print(f"commit {commit.hash} ({commit.author}, {formatted_date}){branch_label}")
            print(commit.message)
            print()

    



        