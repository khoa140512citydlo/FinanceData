from __future__ import annotations

from dataclasses import dataclass

import pandas as pd
from faker import Faker

from app.utils.time_utils import utc_now_iso


@dataclass
class UserGeneratorConfig:
    count: int = 1000
    seed: int = 42


def generate_users(config: UserGeneratorConfig | None = None) -> pd.DataFrame:
    config = config or UserGeneratorConfig()
    faker = Faker()
    Faker.seed(config.seed)
    faker.seed_instance(config.seed)

    rows = []
    risk_levels = ["low", "medium", "high", "critical"]
    countries = ["US", "VN", "SG", "GB", "DE", "JP", "AU"]
    occupations = ["Analyst", "Engineer", "Trader", "Researcher", "Consultant", "Manager", "Developer"]

    for idx in range(1, config.count + 1):
        rows.append(
            {
                "record_type": "user",
                "user_id": f"USR-{idx:05d}",
                "full_name": faker.name(),
                "email": faker.email(),
                "phone_number": faker.phone_number(),
                "address": faker.address().replace("\n", ", "),
                "country": faker.random_element(countries),
                "occupation": faker.random_element(occupations),
                "risk_level": faker.random_element(risk_levels),
                "source": "synthetic",
                "timestamp": utc_now_iso(),
                "asset_type": None,
            }
        )

    return pd.DataFrame(rows)
