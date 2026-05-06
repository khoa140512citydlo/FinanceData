from app.generators.fake_user_generator import UserGeneratorConfig, generate_users
from app.generators.fake_wallet_generator import generate_wallets
from app.transformers.masking import mask_email, mask_wallet
from app.transformers.pii_classifier import classify_pii


def test_masking_helpers():
    assert mask_email("john.doe@example.com") == "j***@example.com"
    assert mask_wallet("0x71C7656EC7ab88abcdef") == "0x71C7**********"


def test_generate_users_and_wallets():
    users = generate_users(UserGeneratorConfig(count=5, seed=7))
    wallets = generate_wallets(users, seed=7)
    assert len(users) == 5
    assert len(wallets) == 5
    assert {"user_id", "email", "risk_level"}.issubset(users.columns)
    assert {"user_id", "wallet_address", "blockchain"}.issubset(wallets.columns)


def test_pii_classifier_on_user_rows():
    users = generate_users(UserGeneratorConfig(count=2, seed=11))
    classified = classify_pii(users)
    assert classified["pii_detected"].all()
    assert classified["pii_fields"].str.contains("email").all()
