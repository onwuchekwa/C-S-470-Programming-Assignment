import random
import matplotlib.pyplot as plt

def monty_hall_simulation(total_trials):
    switch_wins = 0
    stay_wins = 0

    switch_percentages = []
    stay_percentages = []
    trials_list = []

    doors = [0, 1, 2]

    for trial in range(1, total_trials + 1):
        car = random.choice(doors)
        guess = random.choice(doors)

        available_doors = []
        for d in doors:
            if d != guess and d != car:
                available_doors.append(d)
        opened = available_doors[0]

        remaining_doors = []
        for d in doors:
            if d != guess and d != opened:
                remaining_doors.append(d)
        switch_choice = remaining_doors[0]

        if switch_choice == car:
            switch_wins += 1
        if guess == car:
            stay_wins += 1

        switch_percentages.append(switch_wins / trial)
        stay_percentages.append(stay_wins / trial)
        trials_list.append(trial)

    switch_win_rate = switch_wins / total_trials
    stay_win_rate = stay_wins / total_trials

    return switch_percentages, stay_percentages, trials_list, switch_win_rate, stay_win_rate


def monty_hall_plot(switch_percentages, stay_percentages, trials_list, total_trials):
    plt.figure(figsize=(10, 6))
    plt.plot(trials_list, switch_percentages, label="Switch Strategy", color='blue')
    plt.plot(trials_list, stay_percentages, label="Stay Strategy", color='red')
    plt.axhline(2/3, color='blue', linestyle='--', alpha=0.5, label="Theoretical Switch (66.7%)")
    plt.axhline(1/3, color='red', linestyle='--', alpha=0.5, label="Theoretical Stay (33.3%)")
    plt.xlabel("Number of Games")
    plt.ylabel("Winning Percentage")
    plt.title(f"Monty Hall Problem: Win Rate Convergence ({total_trials} trials)")
    plt.legend()
    plt.grid(True)
    plt.show()


def run_experiments(trial_list):
    for total_trials in trial_list:
        switch_percentages, stay_percentages, trials, switch_win_rate, stay_win_rate = monty_hall_simulation(total_trials)

        print(f"\nAfter {total_trials} trials:")
        print(f"Switch win rate: {switch_win_rate:.4f}")
        print(f"Stay win rate: {stay_win_rate:.4f}")

        monty_hall_plot(switch_percentages, stay_percentages, trials, total_trials)


def main():
    trial_list = [1000, 10000, 100000]
    run_experiments(trial_list)


if __name__ == "__main__":
    main()
