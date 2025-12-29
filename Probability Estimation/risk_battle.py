import random
import matplotlib.pyplot as plt

def roll_dice(num_dice):
    rolls = []
    for _ in range(num_dice):
        rolls.append(random.randint(1, 6))
    return sorted(rolls, reverse=True)

def battle_round(attacker_armies, defender_armies):
    attacker_dice = min(3, attacker_armies - 1)
    defender_dice = min(2, defender_armies)
    
    attacker_rolls = roll_dice(attacker_dice)
    defender_rolls = roll_dice(defender_dice)
    
    attacker_losses = 0
    defender_losses = 0
    
    for attacker, defender in zip(attacker_rolls, defender_rolls):
        if attacker > defender:
            defender_losses += 1
        else:
            attacker_losses += 1 
    return attacker_losses, defender_losses

def full_battle(attacker_armies, defender_armies):
    while attacker_armies > 1 and defender_armies > 0:
        attacker_losses, defender_losses = battle_round(attacker_armies, defender_armies)
        attacker_armies -= attacker_losses
        defender_armies -= defender_losses
    return attacker_armies, defender_armies

def monte_carlo_round(attacker_dice, defender_dice, trials):
    outcomes = {}
    for _ in range(trials):
        attacker_rolls = roll_dice(attacker_dice)
        defender_rolls = roll_dice(defender_dice)
        attacker_losses = 0
        defender_losses = 0
        for attacker, defender in zip(attacker_rolls, defender_rolls):
            if attacker > defender:
                defender_losses += 1
            else:
                attacker_losses += 1
        outcomes[(attacker_losses, defender_losses)] = outcomes.get((attacker_losses, defender_losses), 0) + 1
    for key in outcomes:
        outcomes[key] /= trials
    return outcomes

def monte_carlo_territory(trials, defender_start=5, attacker_range=range(2, 21)):
    results = {}
    for attacker_armies in attacker_range:
        wins = 0
        for _ in range(trials):
            final_attack, final_defense = full_battle(attacker_armies, defender_start)
            if final_attack > 1:
                wins += 1
        results[attacker_armies] = wins / trials
    
    plt.figure(figsize=(10,6))
    plt.plot(list(results.keys()), list(results.values()), marker='o')
    plt.axhline(0.5, color='gray', linestyle='--', label="50% threshold")
    plt.axhline(0.8, color='orange', linestyle='--', label="80% threshold")
    plt.xlabel("Number of Attacker Armies")
    plt.ylabel("Probability Attacker Wins Territory")
    plt.title(f"Attacker Win Probability vs Attacker Armies (Defender = {defender_start})")
    plt.legend()
    plt.grid(True)
    plt.show()
    
    return results

def monte_carlo_final_distribution(trials, attacker_start=10, defender_start=10):
    results = {}
    for _ in range(trials):
        final_attack, final_defense = full_battle(attacker_start, defender_start)
        results[(final_attack, final_defense)] = results.get((final_attack, final_defense), 0) + 1
    for key in results:
        results[key] /= trials
    print("\nFinal Army Probabilities (attacker, defender):")
    for key in sorted(results.keys(), reverse=True):
        print(f"{key}: {results[key]:.4f}")
    return results

def main():
    random.seed(42)
    trials = 10000

    print("=== Part (a): Single Round Outcome Probabilities ===")
    for attacker_rolls in [1,2,3]:
        for defender_rolls in [1,2]:
            probabilities = monte_carlo_round(attacker_rolls, defender_rolls, trials)
            for outcome, probability in sorted(probabilities.items()):
                print(f"Attacker lost {outcome[0]}, Defender lost {outcome[1]}: {probability:.4f}")
    
    print("\n=== Part (b): Territory Win Probability ===")
    territory_probabilities = monte_carlo_territory(trials, defender_start=5, attacker_range=range(2, 21))
    min_50 = min_80 = None
    for armies, probability in territory_probabilities.items():
        if probability >= 0.5 and min_50 is None:
            min_50 = armies
        if probability >= 0.8 and min_80 is None:
            min_80 = armies
    print(f"Minimum armies for 50% win: {min_50}")
    print(f"Minimum armies for 80% win: {min_80}")

    print("\n=== Part (c): Final Army Distribution for 10 vs 10 ===")
    final_probs = monte_carlo_final_distribution(trials, attacker_start=10, defender_start=10)

if __name__ == "__main__":
    main()
