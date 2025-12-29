import random

def st_petersburg_game():
    tosses = 1
    while random.randint(0, 1) == 1:  # 1 = head, 0 = tail
        tosses += 1
    return 2 ** tosses

def test_st_petersburg_game(trial_sizes):
    for size in trial_sizes:
        total, max_win = 0, 0
        for _ in range(size):
            win = st_petersburg_game()
            total += win
            if win > max_win:
                max_win = win
        average = total / size
        print(f"Trials: {size}, Total Winning: ${total:.2f}. Average winning: ${average:.2f}, Maximum Win: ${max_win:.2f}")

def main():
    test_st_petersburg_game([100, 1000, 10000, 100000, 1000000])

if __name__ == "__main__":
    main()
