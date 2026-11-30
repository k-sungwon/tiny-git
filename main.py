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