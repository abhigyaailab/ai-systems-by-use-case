"""Chapter 24: will this model fit? GB means 10**9 bytes."""


def weights_gb(parameters_billion, bits):
    return parameters_billion * bits / 8


def cache_gb(layers, kv_heads, head_size, tokens, users, bytes_each=2):
    """Notes the model keeps for every token: one key and one value per layer."""
    return 2 * layers * kv_heads * head_size * tokens * users * bytes_each / 1e9


def users_that_fit(gpu_gb, model_gb, one_user_gb, spare=0.1):
    room = gpu_gb * (1 - spare) - model_gb
    return max(0, int(room // one_user_gb))


if __name__ == "__main__":
    one = cache_gb(layers=32, kv_heads=8, head_size=128, tokens=8000, users=1)
    print(f"cache for one 8,000-token chat: {one:.2f} GB")
    for bits in (16, 8, 4):
        w = weights_gb(8, bits)
        print(f"{bits:2} bits: weights {w:.0f} GB, {users_that_fit(24, w, one)} chats on a 24 GB card")
