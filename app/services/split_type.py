from abc import ABC, abstractmethod
from app.models.expense import SplitTypeEnum


class SplitType(ABC):
    @abstractmethod
    def calculate(
        self, amount: float, member_ids: list, extra_params: dict = None
    ) -> dict:
        pass


class EqualSplit(SplitType):
    def calculate(
        self, amount: float, member_ids: list, extra_params: dict = None
    ) -> dict:
        per_person = amount / len(member_ids)
        return {user_id: per_person for user_id in member_ids}


class CustomSplit(SplitType):
    def calculate(
        self, amount: float, member_ids: list, extra_params: dict = None
    ) -> dict:
        if not extra_params or "splits" not in extra_params:
            raise ValueError("Custom splits required for custom split")
        splits = extra_params["splits"].copy()

        total_custom = sum(splits.values())
        remaining = amount - total_custom

        if "paid_by" in extra_params:
            paid_by_id = extra_params["paid_by"]
            splits[paid_by_id] = splits.get(paid_by_id, 0) + remaining

        return splits


class PercentageSplit(SplitType):
    def calculate(
        self, amount: float, member_ids: list, extra_params: dict = None
    ) -> dict:
        if not extra_params or "percentages" not in extra_params:
            raise ValueError("Percentages required for percentage split")

        percentages = {int(k): v for k, v in extra_params["percentages"].items()}

        if sum(percentages.values()) != 100:
            raise ValueError("Percentages must sum to 100")

        splits = {
            user_id: round(amount * percentages.get(user_id, 0) / 100, 2)
            for user_id in member_ids
        }

        total_splits = sum(splits.values())
        remaining = round(amount - total_splits, 2)

        if "paid_by" in extra_params:
            paid_by_id = extra_params["paid_by"]
            splits[paid_by_id] = splits.get(paid_by_id, 0) + remaining

        return splits


class SplitFactory:
    @staticmethod
    def get_split_type(split_type: str) -> SplitType:
        if isinstance(split_type, SplitTypeEnum):
            st_val = split_type.value
        else:
            st_val = str(split_type).lower()

        if st_val == SplitTypeEnum.equal.value:
            return EqualSplit()
        elif st_val == SplitTypeEnum.percentage.value:
            return PercentageSplit()
        elif st_val == SplitTypeEnum.custom.value:
            return CustomSplit()
        else:
            raise ValueError(f"Unknown split type: {split_type}")
