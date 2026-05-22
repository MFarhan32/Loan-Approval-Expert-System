def combine_cf(cf1, cf2):

    # Both positive
    if cf1 >= 0 and cf2 >= 0:
        return cf1 + cf2 * (1 - cf1)

    # Both negative
    elif cf1 < 0 and cf2 < 0:
        return cf1 + cf2 * (1 + cf1)

    # One positive one negative
    else:
        denominator = 1 - min(abs(cf1), abs(cf2))

        if denominator == 0:
            return 0

        return (cf1 + cf2) / denominator