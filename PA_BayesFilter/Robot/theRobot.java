
import javax.swing.*;
import java.awt.event.*;
import java.awt.Color;
import java.awt.Font;
import java.awt.Graphics;
import java.lang.*;
import javax.swing.JComponent;
import javax.swing.JFrame;
import java.io.*;
import java.util.Random;
import java.util.Scanner;
import java.net.*;

// This class draws the probability map and value iteration map that you create to the window
// You need only call updateProbs() and updateValues() from your theRobot class to update these maps
class mySmartMap extends JComponent implements KeyListener {
    public static final int NORTH = 0;
    public static final int SOUTH = 1;
    public static final int EAST = 2;
    public static final int WEST = 3;
    public static final int STAY = 4;

    int currentKey;

    int winWidth, winHeight;
    double sqrWdth, sqrHght;
    Color gris = new Color(170, 170, 170);
    Color myWhite = new Color(220, 220, 220);
    World mundo;

    int gameStatus;

    double[][] probs;
    double[][] vals;

    public mySmartMap(int w, int h, World wld) {
        mundo = wld;
        probs = new double[mundo.width][mundo.height];
        vals = new double[mundo.width][mundo.height];
        winWidth = w;
        winHeight = h;

        sqrWdth = (double) w / mundo.width;
        sqrHght = (double) h / mundo.height;
        currentKey = -1;

        addKeyListener(this);

        gameStatus = 0;
    }

    public void addNotify() {
        super.addNotify();
        requestFocus();
    }

    public void setWin() {
        gameStatus = 1;
        repaint();
    }

    public void setLoss() {
        gameStatus = 2;
        repaint();
    }

    public void updateProbs(double[][] _probs) {
        for (int y = 0; y < mundo.height; y++) {
            for (int x = 0; x < mundo.width; x++) {
                probs[x][y] = _probs[x][y];
            }
        }

        repaint();
    }

    public void updateValues(double[][] _vals) {
        for (int y = 0; y < mundo.height; y++) {
            for (int x = 0; x < mundo.width; x++) {
                vals[x][y] = _vals[x][y];
            }
        }

        repaint();
    }

    public void paint(Graphics g) {
        paintProbs(g);
        // paintValues(g);
    }

    public void paintProbs(Graphics g) {
        double maxProbs = 0.0;
        int mx = 0, my = 0;
        for (int y = 0; y < mundo.height; y++) {
            for (int x = 0; x < mundo.width; x++) {
                if (probs[x][y] > maxProbs) {
                    maxProbs = probs[x][y];
                    mx = x;
                    my = y;
                }
                if (mundo.grid[x][y] == 1) {
                    g.setColor(Color.black);
                    g.fillRect((int) (x * sqrWdth), (int) (y * sqrHght), (int) sqrWdth, (int) sqrHght);
                } else if (mundo.grid[x][y] == 0) {
                    // g.setColor(myWhite);

                    int col = (int) (255 * Math.sqrt(probs[x][y]));
                    if (col > 255)
                        col = 255;
                    g.setColor(new Color(255 - col, 255 - col, 255));
                    g.fillRect((int) (x * sqrWdth), (int) (y * sqrHght), (int) sqrWdth, (int) sqrHght);
                } else if (mundo.grid[x][y] == 2) {
                    g.setColor(Color.red);
                    g.fillRect((int) (x * sqrWdth), (int) (y * sqrHght), (int) sqrWdth, (int) sqrHght);
                } else if (mundo.grid[x][y] == 3) {
                    g.setColor(Color.green);
                    g.fillRect((int) (x * sqrWdth), (int) (y * sqrHght), (int) sqrWdth, (int) sqrHght);
                }

            }
            if (y != 0) {
                g.setColor(gris);
                g.drawLine(0, (int) (y * sqrHght), (int) winWidth, (int) (y * sqrHght));
            }
        }
        for (int x = 0; x < mundo.width; x++) {
            g.setColor(gris);
            g.drawLine((int) (x * sqrWdth), 0, (int) (x * sqrWdth), (int) winHeight);
        }

        // System.out.println("repaint maxProb: " + maxProbs + "; " + mx + ", " + my);

        g.setColor(Color.green);
        g.drawOval((int) (mx * sqrWdth) + 1, (int) (my * sqrHght) + 1, (int) (sqrWdth - 1.4), (int) (sqrHght - 1.4));

        if (gameStatus == 1) {
            g.setColor(Color.green);
            g.drawString("You Won!", 8, 25);
        } else if (gameStatus == 2) {
            g.setColor(Color.red);
            g.drawString("You're a Loser!", 8, 25);
        }
    }

    public void paintValues(Graphics g) {
        double maxVal = -99999, minVal = 99999;
        int mx = 0, my = 0;

        for (int y = 0; y < mundo.height; y++) {
            for (int x = 0; x < mundo.width; x++) {
                if (mundo.grid[x][y] != 0)
                    continue;

                if (vals[x][y] > maxVal)
                    maxVal = vals[x][y];
                if (vals[x][y] < minVal)
                    minVal = vals[x][y];
            }
        }
        if (minVal == maxVal) {
            maxVal = minVal + 1;
        }

        int offset = winWidth + 20;
        for (int y = 0; y < mundo.height; y++) {
            for (int x = 0; x < mundo.width; x++) {
                if (mundo.grid[x][y] == 1) {
                    g.setColor(Color.black);
                    g.fillRect((int) (x * sqrWdth) + offset, (int) (y * sqrHght), (int) sqrWdth, (int) sqrHght);
                } else if (mundo.grid[x][y] == 0) {
                    // g.setColor(myWhite);

                    // int col = (int)(255 * Math.sqrt((vals[x][y]-minVal)/(maxVal-minVal)));
                    int col = (int) (255 * (vals[x][y] - minVal) / (maxVal - minVal));
                    if (col > 255)
                        col = 255;
                    g.setColor(new Color(255 - col, 255 - col, 255));
                    g.fillRect((int) (x * sqrWdth) + offset, (int) (y * sqrHght), (int) sqrWdth, (int) sqrHght);
                } else if (mundo.grid[x][y] == 2) {
                    g.setColor(Color.red);
                    g.fillRect((int) (x * sqrWdth) + offset, (int) (y * sqrHght), (int) sqrWdth, (int) sqrHght);
                } else if (mundo.grid[x][y] == 3) {
                    g.setColor(Color.green);
                    g.fillRect((int) (x * sqrWdth) + offset, (int) (y * sqrHght), (int) sqrWdth, (int) sqrHght);
                }

            }
            if (y != 0) {
                g.setColor(gris);
                g.drawLine(offset, (int) (y * sqrHght), (int) winWidth + offset, (int) (y * sqrHght));
            }
        }
        for (int x = 0; x < mundo.width; x++) {
            g.setColor(gris);
            g.drawLine((int) (x * sqrWdth) + offset, 0, (int) (x * sqrWdth) + offset, (int) winHeight);
        }
    }

    public void keyPressed(KeyEvent e) {
        // System.out.println("keyPressed");
    }

    public void keyReleased(KeyEvent e) {
        // System.out.println("keyReleased");
    }

    public void keyTyped(KeyEvent e) {
        char key = e.getKeyChar();
        // System.out.println(key);

        switch (key) {
            case 'i':
                currentKey = NORTH;
                break;
            case ',':
                currentKey = SOUTH;
                break;
            case 'j':
                currentKey = WEST;
                break;
            case 'l':
                currentKey = EAST;
                break;
            case 'k':
                currentKey = STAY;
                break;
        }
    }
}

// This is the main class that you will add to in order to complete the lab
public class theRobot extends JFrame {
    // Constants for Automatic nodes
    private static final double GAMMA = 0.9; // discount factor
    private static final double EPSILON = 0.01; // threshold for convergence
    private static final double GOAL_REWARD = 100.0; // reward for reaching the goal
    private static final double STAIRWELL_PENALTY = -100.0; // penalty for falling down a stairwell
    private static final double STEP_COST = -1.0; // cost for each step taken
    private int approachMode = 1; // 1 for MEU, 2 for Info Gathering + Utility

    // Mapping of actions to integers
    public static final int NORTH = 0;
    public static final int SOUTH = 1;
    public static final int EAST = 2;
    public static final int WEST = 3;
    public static final int STAY = 4;

    Color bkgroundColor = new Color(230, 230, 230);

    static mySmartMap myMaps; // instance of the class that draw everything to the GUI
    String mundoName;

    World mundo; // mundo contains all the information about the world. See World.java
    double moveProb, sensorAccuracy; // stores probabilies that the robot moves in the intended direction
                                     // and the probability that a sonar reading is correct, respectively

    // variables to communicate with the Server via sockets
    public Socket s;
    public BufferedReader sin;
    public PrintWriter sout;

    // variables to store information entered through the command-line about the
    // current scenario
    boolean isManual = false; // determines whether you (manual) or the AI (automatic) controls the robots
                              // movements
    boolean knownPosition = false;
    int startX = -1, startY = -1;
    int decisionDelay = 250;

    // store your probability map (for position of the robot in this array
    double[][] probs;

    // store your computed value of being in each state (x, y)
    double[][] Vs;

    public theRobot(String _manual, int _decisionDelay, int _approach) {
        // initialize variables as specified from the command-line
        if (_manual.equals("automatic"))
            isManual = false;
        else
            isManual = true;
        decisionDelay = _decisionDelay;
        approachMode = _approach;

        // get a connection to the server and get initial information about the world
        initClient();

        // Read in the world
        mundo = new World(mundoName);

        // set up the GUI that displays the information you compute
        int width = 500;
        int height = 500;
        int bar = 20;
        setSize(width, height + bar);
        getContentPane().setBackground(bkgroundColor);
        setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        setBounds(0, 0, width, height + bar);
        myMaps = new mySmartMap(width, height, mundo);
        getContentPane().add(myMaps);

        setVisible(true);
        setTitle("Probability and Value Maps");

        doStuff(); // Function to have the robot move about its world until it gets to its goal or
                   // falls in a stairwell
    }

    // this function establishes a connection with the server and learns
    // 1 -- which world it is in
    // 2 -- it's transition model (specified by moveProb)
    // 3 -- it's sensor model (specified by sensorAccuracy)
    // 4 -- whether it's initial position is known. if known, its position is stored
    // in (startX, startY)
    public void initClient() {
        int portNumber = 3333;
        String host = "localhost";

        try {
            s = new Socket(host, portNumber);
            sout = new PrintWriter(s.getOutputStream(), true);
            sin = new BufferedReader(new InputStreamReader(s.getInputStream()));

            mundoName = sin.readLine();
            moveProb = Double.parseDouble(sin.readLine());
            sensorAccuracy = Double.parseDouble(sin.readLine());
            System.out.println("Need to open the mundo: " + mundoName);
            System.out.println("moveProb: " + moveProb);
            System.out.println("sensorAccuracy: " + sensorAccuracy);

            // find out of the robots position is know
            String _known = sin.readLine();
            if (_known.equals("known")) {
                knownPosition = true;
                startX = Integer.parseInt(sin.readLine());
                startY = Integer.parseInt(sin.readLine());
                System.out.println("Robot's initial position is known: " + startX + ", " + startY);
            } else {
                System.out.println("Robot's initial position is unknown");
            }
        } catch (IOException e) {
            System.err.println("Caught IOException: " + e.getMessage());
        }
    }

    // function that gets human-specified actions
    // 'i' specifies the movement up
    // ',' specifies the movement down
    // 'l' specifies the movement right
    // 'j' specifies the movement left
    // 'k' specifies the movement stay
    int getHumanAction() {
        System.out.println("Reading the action selected by the user");
        while (myMaps.currentKey < 0) {
            try {
                Thread.sleep(50);
            } catch (InterruptedException ex) {
                Thread.currentThread().interrupt();
            }
        }
        int a = myMaps.currentKey;
        myMaps.currentKey = -1;

        System.out.println("Action: " + a);

        return a;
    }

    // initializes the probabilities of where the AI is
    void initializeProbabilities() {
        probs = new double[mundo.width][mundo.height];
        // if the robot's initial position is known, reflect that in the probability map
        if (knownPosition) {
            for (int y = 0; y < mundo.height; y++) {
                for (int x = 0; x < mundo.width; x++) {
                    if ((x == startX) && (y == startY))
                        probs[x][y] = 1.0;
                    else
                        probs[x][y] = 0.0;
                }
            }
        } else { // otherwise, set up a uniform prior over all the positions in the world that
                 // are open spaces
            int count = 0;

            for (int y = 0; y < mundo.height; y++) {
                for (int x = 0; x < mundo.width; x++) {
                    if (mundo.grid[x][y] == 0)
                        count++;
                }
            }

            for (int y = 0; y < mundo.height; y++) {
                for (int x = 0; x < mundo.width; x++) {
                    if (mundo.grid[x][y] == 0)
                        probs[x][y] = 1.0 / count;
                    else
                        probs[x][y] = 0;
                }
            }
        }

        myMaps.updateProbs(probs);
    }

    // Helper method to check if a position is valid and not a wall
    private boolean isValidPosition(int x, int y) {
        return x >= 0 && x < mundo.width && y >= 0 && y < mundo.height && mundo.grid[x][y] != 1;
    }

    // Helper method to check if position is goal
    private boolean isGoal(int x, int y) {
        return mundo.grid[x][y] == 3;
    }

    // Helper method to check if position is stairwell
    private boolean isStairwell(int x, int y) {
        return mundo.grid[x][y] == 2;
    }

    // Helper method to get new position after movement
    private int[] getNewPosition(int x, int y, int action) {
        int newX = x;
        int newY = y;

        switch (action) {
            case NORTH:
                newY--;
                break;
            case SOUTH:
                newY++;
                break;
            case WEST:
                newX--;
                break;
            case EAST:
                newX++;
                break;
            case STAY:
                // Position remains the same
                break;
        }

        // Check if new position is valid (not a wall and within bounds)
        if (!isValidPosition(newX, newY)) {
            // If movement is invalid, stay in current position
            return new int[] { x, y };
        }

        return new int[] { newX, newY };
    }

    // Helper method to calculate movement probability
    private double getActionProbability(int intendedAction, int actualAction) {
        if (intendedAction == actualAction) {
            return moveProb; // p_m - probability of moving as intended
        } else {
            return (1.0 - moveProb) / 4.0; // Equal probability for other 4 directions
        }
    }

    // Helper method to calculate sensor probability
    private double calculateSensorProbability(int x, int y, String sensorReadings) {
        double probability = 1.0;

        // For each sensor direction (north, south, east, west)
        for (int direction = 0; direction < 4; direction++) {
            boolean actualReading = getActualSensorReading(x, y, direction);
            boolean observedReading = sensorReadings.charAt(direction) == '1';

            if (actualReading == observedReading) {
                probability *= sensorAccuracy; // p_s - correct reading
            } else {
                probability *= (1.0 - sensorAccuracy); // 1-p_s - incorrect reading
            }
        }

        return probability;
    }

    // Helper method to get what the sensor should actually read at a position
    private boolean getActualSensorReading(int x, int y, int direction) {
        int adjX = x, adjY = y;

        switch (direction) {
            case 0: // NORTH
                adjY--;
                break;
            case 1: // SOUTH
                adjY++;
                break;
            case 2: // EAST
                adjX++;
                break;
            case 3: // WEST
                adjX--;
                break;
        }

        // Return true if adjacent cell is a wall or out of bounds
        return !isValidPosition(adjX, adjY);
    }

    // TODO (FILTERING ASSIGNMENT): update the probabilities of where the AI thinks
    // it is based on the action selected and the new sonar readings
    // To do this, you should update the 2D-array "probs"
    // Note: sonars is a bit string with four characters, specifying the sonar
    // reading in the direction of North, South, East, and West
    // For example, the sonar string 1001, specifies that the sonars found a wall in
    // the North and West directions, but not in the South and East directions
    void updateProbabilities(int action, String sonars) {
        // TODO (FILTERING ASSIGNMENT): add your filtering code here

        // Step 1: Create temporary array for prediction step
        double[][] tempProbs = new double[mundo.width][mundo.height];

        // Prediction Step: Bel'(x_t) = ∑ P(x_t | a_t, x_{t-1}) * Bel(x_{t-1})
        for (int x = 0; x < mundo.width; x++) {
            for (int y = 0; y < mundo.height; y++) {
                tempProbs[x][y] = 0.0;
            }
        }

        // For each possible previous state
        for (int prevX = 0; prevX < mundo.width; prevX++) {
            for (int prevY = 0; prevY < mundo.height; prevY++) {
                if (probs[prevX][prevY] > 0) {
                    // Consider all possible actual movements from this state
                    for (int actualAction = 0; actualAction < 5; actualAction++) {
                        double actionProb = getActionProbability(action, actualAction);
                        int[] newPos = getNewPosition(prevX, prevY, actualAction);

                        tempProbs[newPos[0]][newPos[1]] += actionProb * probs[prevX][prevY];
                    }
                }
            }
        }

        // Step 2: Update Step with sensor readings
        double normalizationFactor = 0.0;

        for (int x = 0; x < mundo.width; x++) {
            for (int y = 0; y < mundo.height; y++) {
                // Bel(x_t) = η * P(z_t | x_t) * Bel'(x_t)
                double sensorProb = calculateSensorProbability(x, y, sonars);
                probs[x][y] = sensorProb * tempProbs[x][y];
                normalizationFactor += probs[x][y];
            }
        }

        // Step 3: Normalize the probabilities
        if (normalizationFactor > 0) {
            for (int x = 0; x < mundo.width; x++) {
                for (int y = 0; y < mundo.height; y++) {
                    probs[x][y] /= normalizationFactor;
                }
            }
        }

        // Step 4: Zero out impossible states (goal and stairwell if game not over)
        // Check if game is still ongoing by looking at sonars length
        if (sonars.length() <= 4) { // Game is still ongoing
            double totalProb = 0.0;

            // First pass: zero out goal and stairwell probabilities
            for (int x = 0; x < mundo.width; x++) {
                for (int y = 0; y < mundo.height; y++) {
                    if (isGoal(x, y) || isStairwell(x, y)) {
                        probs[x][y] = 0.0;
                    }
                    totalProb += probs[x][y];
                }
            }

            // Second pass: renormalize after zeroing out impossible states
            if (totalProb > 0) {
                for (int x = 0; x < mundo.width; x++) {
                    for (int y = 0; y < mundo.height; y++) {
                        probs[x][y] /= totalProb;
                    }
                }
            }
        }

        myMaps.updateProbs(probs); // make sure to call this function after updating your probabilities so that the
                                   // new probabilities will show up in the probability map on the GUI
    }

    // This is the function to implement to make the robot move using your AI;
    // (FILTERING ASSIGNMENT): You do NOT need to write this function yet; it can
    // remain as is
    int automaticAction() {
        // TODO (MDP ASSIGNMENT): automatically determine the action the robot should
        // take

        if (approachMode == 1) {
            return selectActionMEU();
        } else {
            return selectActionInfoGathering();
        }
    }

    // Task 1: Value Iteration Implementation
    void valueIteration() {
        // TODO (MDP ASSIGNMENT): implement value iteration to compute the value of
        // being in each state (x, y)

        // Initialize the value array
        Vs = new double[mundo.width][mundo.height];

        // Initialize all values to 0
        for (int y = 0; y < mundo.height; y++) {
            for (int x = 0; x < mundo.width; x++) {
                Vs[x][y] = 0.0;
            }
        }

        boolean converged = false;
        int iteration = 0;

        System.out.println("Starting Value Iteration...");

        while (!converged) {
            converged = true;
            double maxDelta = 0.0;

            // Create temporary array to hold new values
            double[][] newVs = new double[mundo.width][mundo.height];
            for (int y = 0; y < mundo.height; y++) {
                for (int x = 0; x < mundo.width; x++) {
                    // If it's a wall, skip
                    if (mundo.grid[x][y] == 1) {
                        newVs[x][y] = 0.0;
                        continue;
                    }

                    // Terminal states (goal and stairwell ) have fixed values
                    if (isGoal(x, y)) {
                        newVs[x][y] = GOAL_REWARD;
                        continue;
                    }

                    if (isStairwell(x, y)) {
                        newVs[x][y] = STAIRWELL_PENALTY;
                        continue;
                    }

                    // for openspaces, compute max expected value over all actions
                    double maxActionValue = Double.NEGATIVE_INFINITY;

                    // Try each action
                    for (int action = 0; action < 5; action++) {
                        double actionValue = computeQValue(x, y, action);
                        if (actionValue > maxActionValue) {
                            maxActionValue = actionValue;
                        }
                    }

                    newVs[x][y] = getReward(x, y) + GAMMA * maxActionValue;

                    // Check for convergence
                    double delta = Math.abs(newVs[x][y] - Vs[x][y]);
                    if (delta > maxDelta) {
                        maxDelta = delta;
                    }
                    if (delta > EPSILON) {
                        converged = false;
                    }
                }
            }

            // Copy new values back to Vs
            for (int y = 0; y < mundo.height; y++) {
                for (int x = 0; x < mundo.width; x++) {
                    Vs[x][y] = newVs[x][y];
                }
            }

            iteration++;
            if (iteration <= 5 || iteration % 10 == 0) {
                System.out.println("Iteration " + iteration + " - max delta: = " + maxDelta);
            }
        }

        System.out.println("Value Iteration converged after " + iteration + " iterations.");
        myMaps.updateValues(Vs);
    }

    // Helper method to compute Q-value for a state-action pair
    private double computeQValue(int x, int y, int intendedAction) {
        double qValue = 0.0;

        // Consider all possible actual movements
        for (int actualAction = 0; actualAction < 5; actualAction++) {
            double actionProb = getActionProbability(intendedAction, actualAction);
            int[] newPos = getNewPosition(x, y, actualAction);

            qValue += actionProb * Vs[newPos[0]][newPos[1]];
        }

        return qValue;
    }

    // Helper method to get reward for being in a state
    private double getReward(int x, int y) {
        if (isGoal(x, y)) {
            return GOAL_REWARD;
        } else if (isStairwell(x, y)) {
            return STAIRWELL_PENALTY;
        } else {
            return STEP_COST;
        }
    }

    // Task 2: Action Selection - Approach 1 (Maximum Expected Utility)
    int selectActionMEU() {
        // TODO (MDP ASSIGNMENT): implement action selection using Maximum Expected
        // Utility (MEU)

        double maxExpectedUtility = Double.NEGATIVE_INFINITY;
        int bestAction = STAY;

        // Compute expected utility for each action
        for (int action = 0; action < 5; action++) {
            double expectedUtility = 0.0;

            // Sum over all possible current positions weighted by their probabilities
            for (int y = 0; y < mundo.height; y++) {
                for (int x = 0; x < mundo.width; x++) {
                    if (probs[x][y] > 0.0001) { // Only consider states with non-negligible probability
                        double qValue = computeQValue(x, y, action);
                        expectedUtility += probs[x][y] * qValue;
                    }
                }
            }

            // Update best action if this action has higher expected utility
            if (expectedUtility > maxExpectedUtility) {
                maxExpectedUtility = expectedUtility;
                bestAction = action;
            }
        }

        System.out.println("Selected action (MEU) - Best action for Approach 1: " + actionToString(bestAction)
                + " with expected utility: " + maxExpectedUtility);
        return bestAction;
    }

    // Task 2: Action Selection - Approach 2 (Information Gathering + Utility)
    int selectActionInfoGathering() {
        // TODO (MDP ASSIGNMENT): implement action selection using Information
        // Gathering + Utility

        // This approoach balances exploitation (going to goal) with exploration
        // (reducing uncertainty)
        double entropy = calculateEntropy(); // Calculate current entropy of belief state
        double uncertaintyThreshold = 0.5; // Threshold to switch between exploration and exploitation

        // If uncertainty is high, prioritize information gathering
        if (entropy > uncertaintyThreshold) {
            return selectInformationGatheringAction();
        } else {
            return selectActionMEU(); // Otherwise, exploit using MEU
        }
    }

    // Calculate entropy of the belief state
    private double calculateEntropy() {
        double entropy = 0.0;

        for (int y = 0; y < mundo.height; y++) {
            for (int x = 0; x < mundo.width; x++) {
                if (probs[x][y] > 0.0001) {
                    entropy -= probs[x][y] * Math.log(probs[x][y]);
                }
            }
        }

        return entropy;
    }

    // Select action that maximizes expected information gain
    private int selectInformationGatheringAction() {
        int bestAction = STAY;
        double maxInfoGain = Double.NEGATIVE_INFINITY;

        // For each action, estimate how much it would reduce uncertainty
        for (int action = 0; action < 5; action++) {
            double infoGain = estimateInformationGain(action);
            double expectedUtility = 0.0;

            // Also consider expected utility for tie-breaking
            for (int y = 0; y < mundo.height; y++) {
                for (int x = 0; x < mundo.width; x++) {
                    if (probs[x][y] > 0.0001) {
                        expectedUtility += probs[x][y] * computeQValue(x, y, action);
                    }
                }
            }

            // Combine information gain and expected utility (weighted)
            double combinedScore = 0.6 * infoGain + 0.4 * expectedUtility;

            if (combinedScore > maxInfoGain) {
                maxInfoGain = combinedScore;
                bestAction = action;
            }
        }

        System.out
                .println("Selected action (Info Gathering) - Best action for Approach 2: " + actionToString(bestAction)
                        + " with combined score: " + maxInfoGain);
        return bestAction;
    }

    // Estimate information gain for an action
    private double estimateInformationGain(int action) {
        // Actions that move towards walls/boundaries typically provide more sensor info
        // This is a heuristic approach

        double expectedWalls = 0.0;

        for (int y = 0; y < mundo.height; y++) {
            for (int x = 0; x < mundo.width; x++) {
                if (probs[x][y] > 0.0001) {
                    int[] newPos = getNewPosition(x, y, action);
                    // Count number of walls adjacent to new position
                    int wallCount = 0;
                    for (int dir = 0; dir < 4; dir++) {
                        if (getActualSensorReading(newPos[0], newPos[1], dir)) {
                            wallCount++;
                        }
                    }
                    expectedWalls += probs[x][y] * wallCount;
                }
            }
        }
        return expectedWalls; // More walls = more distinctive sensor readings
    }

    // Helper method to convert action integer to string for printing
    private String actionToString(int action) {
        switch (action) {
            case NORTH:
                return "NORTH";
            case SOUTH:
                return "SOUTH";
            case EAST:
                return "EAST";
            case WEST:
                return "WEST";
            case STAY:
                return "STAY";
            default:
                return "UNKNOWN";
        }
    }

    void doStuff() {
        int action;

        valueIteration(); // TODO (MDP ASSIGNMENT): uncomment, implement function,
        // and use to compute your value function
        initializeProbabilities(); // Initializes the location (probability) map

        while (true) {
            try {
                if (isManual)
                    action = getHumanAction(); // get the action selected by the user (from the keyboard)
                else
                    action = automaticAction(); // TODO (MDP ASSIGNMENT): get the action selected by your AI;

                sout.println(action); // send the action to the Server

                // get sonar readings after the robot moves
                String sonars = sin.readLine();
                // System.out.println("Sonars: " + sonars); // Uncomment if you want to see what
                // the sonar readings are at each time step

                updateProbabilities(action, sonars); // TODO (FILTERING ASSIGNMENT): this function should update the
                                                     // probabilities of where the AI thinks it is

                if (sonars.length() > 4) { // check to see if the robot has reached its goal or fallen down stairs
                    if (sonars.charAt(4) == 'w') {
                        System.out.println("I won!");
                        myMaps.setWin();
                        break;
                    } else if (sonars.charAt(4) == 'l') {
                        System.out.println("I lost!");
                        myMaps.setLoss();
                        break;
                    }
                } else {
                    // here, you'll want to update the position probabilities
                    // since you know that the result of the move as that the robot
                    // was not at the goal or in a stairwell
                }
                Thread.sleep(decisionDelay); // delay that is useful to see what is happening when the AI selects
                                             // actions
                                             // decisionDelay is specified by the send command-line argument, which is
                                             // given in milliseconds
            } catch (IOException e) {
                System.out.println(e);
            } catch (InterruptedException ex) {
                Thread.currentThread().interrupt();
            }
        }
    }

    // java theRobot [manual/automatic] [delay]
    public static void main(String[] args) {
        int approach = 1; // default approach is MEU
        if (args.length >= 3) {
            approach = Integer.parseInt(args[2]);
        }
        theRobot robot = new theRobot(args[0], Integer.parseInt(args[1]), approach); // starts up the robot
    }
}