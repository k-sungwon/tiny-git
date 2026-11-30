from dataclasses import dataclass, field
from datetime import datetime

@dataclass
class Commit:
    hash: str
    message: str
    author: str
    timestamp: datetime
    parents: list[str] = field(default_factory=list)


    