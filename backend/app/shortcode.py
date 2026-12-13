"""Generation of random, URL-safe short codes."""
import secrets

ALPHABET = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
DEFAULT_LENGTH = 7


def new_code(length: int = DEFAULT_LENGTH) -> str:
    """Return a random base62 code.

    `secrets` is used instead of `random` so codes are not predictable.
    With 62^7 (about 3.5 trillion) possible codes, collisions are rare.
    The caller still handles a collision by retrying.
    """
    return "".join(secrets.choice(ALPHABET) for _ in range(length))
