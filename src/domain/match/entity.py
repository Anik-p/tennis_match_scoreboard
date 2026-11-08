from dataclasses import dataclass, field
from domain.enums.match_status import MatchStatus
from domain.match.score import Score
from domain.exceptions import MissingRequiredFieldError
import uuid

@dataclass
class Match:
    id: int | None = None
    uuid: str = ""
    player1_id: int | None = None
    player2_id: int | None = None
    score: Score = field(default_factory=Score)
    status: MatchStatus = MatchStatus.ONGOING
    winner_id: int | None = None

    @classmethod
    def create(cls, player1_id: int, player2_id: int) -> "Match":
        return cls(uuid=str(uuid.uuid4()),
                   player1_id=player1_id,
                   player2_id=player2_id,
                   score=Score(),
                   status=MatchStatus.ONGOING,)

    def is_finished(self) -> bool:
        return self.status == MatchStatus.FINISHED

    def finish(self, winner_id: int) -> None:
        if self.is_finished():
            raise MissingRequiredFieldError("Матч уже завершен")
        self.status = MatchStatus.FINISHED
        self.winner_id = winner_id

    def apply_score(self, new_score: Score, winner_id: int) -> None:
        self.score = new_score
        self.status = new_score.match_status

        if new_score.match_status == MatchStatus.FINISHED:
            self.winner_id = winner_id
        else:
            self.winner_id = None