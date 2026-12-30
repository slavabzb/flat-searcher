from app.models import Flat
from app.schemas.search import RankingWeights, SearchCriteria


class Ranker:
    """Ranks flats based on how well they match user criteria."""

    def rank(
        self,
        flats: list[Flat],
        criteria: SearchCriteria,
        weights: RankingWeights,
    ) -> list[tuple[Flat, float]]:
        """
        Rank flats by weighted score.

        Higher score = better match.
        Score is normalized to 0-100 range.
        """
        if not flats:
            return []

        scored_flats = []
        for flat in flats:
            score = self._calculate_score(flat, criteria, weights)
            scored_flats.append((flat, score))

        # Sort by score descending
        scored_flats.sort(key=lambda x: x[1], reverse=True)

        return scored_flats

    def _calculate_score(
        self,
        flat: Flat,
        criteria: SearchCriteria,
        weights: RankingWeights,
    ) -> float:
        """Calculate weighted score for a single flat."""
        scores = []
        total_weight = 0

        # Price score (lower is better if max price set)
        if criteria.price_max and weights.price > 0:
            if flat.price <= criteria.price_max:
                # Score based on how much below max price
                price_score = 100 * (1 - flat.price / criteria.price_max)
            else:
                price_score = 0
            scores.append(price_score * weights.price)
            total_weight += weights.price

        # Area score (larger is better)
        if flat.area and weights.area > 0:
            # Normalize area: assume 100m² is excellent
            area_score = min(100, flat.area)
            scores.append(area_score * weights.area)
            total_weight += weights.area

        # Metro distance score (closer is better)
        if weights.metro_distance > 0:
            if flat.metro_distance_min is not None:
                # 0 min = 100 score, 20+ min = 0 score
                metro_score = max(0, 100 - flat.metro_distance_min * 5)
            else:
                metro_score = 50  # Unknown metro = medium score
            scores.append(metro_score * weights.metro_distance)
            total_weight += weights.metro_distance

        # Floor score
        if weights.floor > 0 and flat.floor and flat.total_floors:
            floor_score = 100

            # Penalize first floor
            if flat.floor == 1 and criteria.not_first_floor:
                floor_score = 0
            # Penalize last floor
            elif flat.floor == flat.total_floors and criteria.not_last_floor:
                floor_score = 0
            # Middle floors are preferred
            elif flat.total_floors > 2:
                # Best floors are 2nd to (total-1)
                if 1 < flat.floor < flat.total_floors:
                    floor_score = 100
                else:
                    floor_score = 70

            scores.append(floor_score * weights.floor)
            total_weight += weights.floor

        # Photos score (more photos = better)
        if weights.photos_count > 0:
            # Assume photos is JSON array string
            try:
                import json
                photos = json.loads(flat.photos) if flat.photos else []
                # 10+ photos = 100 score
                photos_score = min(100, len(photos) * 10)
            except (json.JSONDecodeError, TypeError):
                photos_score = 0

            scores.append(photos_score * weights.photos_count)
            total_weight += weights.photos_count

        # Calculate weighted average
        if total_weight == 0:
            return 50  # Default score

        final_score = sum(scores) / total_weight
        return round(final_score, 2)
