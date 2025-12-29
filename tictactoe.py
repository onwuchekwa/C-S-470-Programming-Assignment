import numpy as np
import random
from collections import defaultdict

class TicTacToe:
    def __init__(self):
        self.board = [' '] * 9  # 0-8 positions
        self.current_player = 'X'
    
    def copy(self):
        """Create a copy of the current game state"""
        new_game = TicTacToe()
        new_game.board = self.board.copy()
        new_game.current_player = self.current_player
        return new_game
    
    def make_move(self, position):
        """Make a move at the given position"""
        if self.board[position] == ' ':
            self.board[position] = self.current_player
            self.current_player = 'O' if self.current_player == 'X' else 'X'
            return True
        return False
    
    def get_available_moves(self):
        """Return list of available positions"""
        return [i for i in range(9) if self.board[i] == ' ']
    
    def check_winner(self):
        """Check if there's a winner. Returns 'X', 'O', 'Tie', or None"""
        # Winning combinations
        wins = [
            [0, 1, 2], [3, 4, 5], [6, 7, 8],  # rows
            [0, 3, 6], [1, 4, 7], [2, 5, 8],  # columns
            [0, 4, 8], [2, 4, 6]              # diagonals
        ]
        
        for combo in wins:
            if (self.board[combo[0]] == self.board[combo[1]] == self.board[combo[2]] 
                and self.board[combo[0]] != ' '):
                return self.board[combo[0]]
        
        # Check for tie
        if ' ' not in self.board:
            return 'Tie'
        
        return None
    
    def is_terminal(self):
        """Check if game is over"""
        return self.check_winner() is not None
    
    def display(self):
        """Display the board"""
        print(f"{self.board[0]}|{self.board[1]}|{self.board[2]}")
        print("-+-+-")
        print(f"{self.board[3]}|{self.board[4]}|{self.board[5]}")
        print("-+-+-")
        print(f"{self.board[6]}|{self.board[7]}|{self.board[8]}")
        print()


def random_rollout(game_state):
    """
    Perform a random rollout from the given game state.
    Returns the outcome: 'X' for X win, 'O' for O win, 'Tie' for tie.
    """
    game = game_state.copy()
    
    while not game.is_terminal():
        available_moves = game.get_available_moves()
        move = random.choice(available_moves)
        game.make_move(move)
    
    return game.check_winner()


def evaluate_first_move(position, num_samples=100000, reward_scheme='standard'):
    """
    Evaluate a first move using random rollouts.
    
    Args:
        position: The position (0-8) for X's first move
        num_samples: Number of random rollouts to perform
        reward_scheme: How to score outcomes
            'standard': Win=1, Tie=0, Loss=-1
            'win_only': Win=1, Tie=0, Loss=0
    
    Returns:
        Dictionary with evaluation statistics
    """
    # Initialize game with X's first move
    initial_game = TicTacToe()
    initial_game.make_move(position)
    
    # Track outcomes
    outcomes = {'X': 0, 'O': 0, 'Tie': 0}
    
    # Perform rollouts
    for _ in range(num_samples):
        result = random_rollout(initial_game)
        outcomes[result] += 1
    
    # Calculate statistics
    win_rate = outcomes['X'] / num_samples
    tie_rate = outcomes['Tie'] / num_samples
    loss_rate = outcomes['O'] / num_samples
    
    # Calculate value based on reward scheme
    if reward_scheme == 'standard':
        value = (outcomes['X'] * 1 + outcomes['Tie'] * 0 + outcomes['O'] * (-1)) / num_samples
    elif reward_scheme == 'win_only':
        value = outcomes['X'] / num_samples
    
    # Calculate standard error
    if reward_scheme == 'standard':
        # For standard scheme: Win=1, Tie=0, Loss=-1
        variance = (outcomes['X'] * (1 - value)**2 + 
                   outcomes['Tie'] * (0 - value)**2 + 
                   outcomes['O'] * (-1 - value)**2) / num_samples
    else:
        # For win_only: binary outcomes
        variance = win_rate * (1 - win_rate)
    
    std_error = np.sqrt(variance / num_samples)
    
    return {
        'position': position,
        'value': value,
        'win_rate': win_rate,
        'tie_rate': tie_rate,
        'loss_rate': loss_rate,
        'num_samples': num_samples,
        'std_error': std_error,
        'confidence_interval_95': (value - 1.96 * std_error, value + 1.96 * std_error)
    }


def position_name(pos):
    """Convert position number to name"""
    if pos == 4:
        return "Center"
    elif pos in [1, 3, 5, 7]:
        return "Edge"
    elif pos in [0, 2, 6, 8]:
        return "Corner"


def main():
    """Main evaluation function"""
    print("=" * 70)
    print("TIC-TAC-TOE RANDOM ROLLOUT EVALUATION")
    print("=" * 70)
    print()
    
    # Define positions to evaluate
    # Center: 4
    # Edge: 1 (top), 3 (left), 5 (right), 7 (bottom) - we'll use 1
    # Corner: 0 (top-left), 2 (top-right), 6 (bottom-left), 8 (bottom-right) - we'll use 0
    
    positions = {
        'Center': 4,
        'Edge': 1,
        'Corner': 0
    }
    
    # Use 100,000 samples for good precision
    num_samples = 100000
    
    print(f"Using {num_samples:,} random rollouts per position")
    print("Reward scheme: Win = +1, Tie = 0, Loss = -1")
    print()
    
    results = {}
    
    for name, pos in positions.items():
        print(f"Evaluating {name} (position {pos})...")
        result = evaluate_first_move(pos, num_samples=num_samples)
        results[name] = result
        
        print(f"  Value estimate: {result['value']:.6f}")
        print(f"  Win rate:  {result['win_rate']:.4f} ({result['win_rate']*100:.2f}%)")
        print(f"  Tie rate:  {result['tie_rate']:.4f} ({result['tie_rate']*100:.2f}%)")
        print(f"  Loss rate: {result['loss_rate']:.4f} ({result['loss_rate']*100:.2f}%)")
        print(f"  Standard error: {result['std_error']:.6f}")
        print(f"  95% CI: [{result['confidence_interval_95'][0]:.6f}, {result['confidence_interval_95'][1]:.6f}]")
        print()
    
    # Determine best action
    print("=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print()
    
    best_action = max(results.items(), key=lambda x: x[1]['value'])
    
    print("Value estimates:")
    for name in ['Center', 'Corner', 'Edge']:
        print(f"  {name}: {results[name]['value']:.6f} ± {results[name]['std_error']:.6f}")
    
    print()
    print(f"Best first move: {best_action[0]} (value = {best_action[1]['value']:.6f})")
    print()
    
    # Additional analysis
    print("=" * 70)
    print("ANALYSIS")
    print("=" * 70)
    print()
    print("Sample size justification:")
    print(f"  With {num_samples:,} samples, standard errors are ≈ 0.001-0.002")
    print(f"  This gives 95% confidence intervals of width ≈ 0.004-0.008")
    print(f"  Sufficient to distinguish between different opening moves")
    print()
    
    # Check if differences are significant
    center_val = results['Center']['value']
    corner_val = results['Corner']['value']
    edge_val = results['Edge']['value']
    
    center_se = results['Center']['std_error']
    corner_se = results['Corner']['std_error']
    edge_se = results['Edge']['std_error']
    
    # Z-test for difference
    diff_center_corner = abs(center_val - corner_val)
    se_diff_center_corner = np.sqrt(center_se**2 + corner_se**2)
    z_center_corner = diff_center_corner / se_diff_center_corner
    
    diff_center_edge = abs(center_val - edge_val)
    se_diff_center_edge = np.sqrt(center_se**2 + edge_se**2)
    z_center_edge = diff_center_edge / se_diff_center_edge
    
    print("Statistical significance (z-scores for differences):")
    print(f"  Center vs Corner: z = {z_center_corner:.2f} {'(significant)' if z_center_corner > 1.96 else '(not significant)'}")
    print(f"  Center vs Edge: z = {z_center_edge:.2f} {'(significant)' if z_center_edge > 1.96 else '(not significant)'}")
    print()
    
    return results


if __name__ == "__main__":
    # Set random seed for reproducibility
    random.seed(42)
    np.random.seed(42)
    
    results = main()