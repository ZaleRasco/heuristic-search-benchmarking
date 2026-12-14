### Written by Zale Rasco for COS 470 Assignment 1 - Search
### run_assignment file specified in assignment description
### Defines run_robots() and run_other()
### Includes an animate function and a helper class to capture output
### Date: 04/16/2023

import os
import sys
import time
from io import StringIO

import py_simulator as bots
from py_messages import MessageHandler
from py_salesman import salesman


# Function for testing robots, with parameters...
#   size: the size of the gridworld
#   obs_count: the number of obstacles in the gridworld
#   max_iterations: controls the maximum number of ticks for each simulation
#   output_type: can be {sequential, animated, file}
#   verbosity: controls the amount of text output
#   h: the heuristic for A* search, can be {taxi, euclid} for taxicab distance or
#       Euclidean distance
def run_robots(
    size=25,
    obs_count=100,
    max_iterations=500,
    output_type="animate",
    verbosity="debugging",
    h="taxi",
):
    robots = ["ReflexBot", "ModelBot", "HillBot", "UniBot", "AStarBot"]
    for bot_name in robots:
        test_run(
            robots=[bot_name],
            size=size,
            obs_count=obs_count,
            max_iterations=max_iterations,
            output_type=output_type,
            verbosity=verbosity,
            hlist=[h],
        )


# Function for testing salesman search, with parameters...
#   searchtype: can be any of {uniform, astar, both}
#   size: the number of cities in the problem
#   verbose: increases the text output when True
#   reps: the number of repetitions
def run_other(searchtype="both", size=7, verbose=True, reps=10):
    salesman(searchtype, size, verbose, reps)


# Function for single run with any number of robots
def test_run(
    robots=["RandoBot"],
    size=25,
    obs_count=0,
    max_iterations=500,
    output_type="animate",
    verbosity="normal",
    hlist=["taxi"],
):
    mh = MessageHandler(verbosity)

    # Create the simulator
    sim = bots.Simulator(size=[size, size], delay=0.5, mh=mh)
    sim.set_drawing_character(empty="⬛️", side_wall="⬜️", top_bottom="⬜️")
    sim.add_random_obstacles(obs_count)

    # Add the right robot
    goal_added = False
    for bot, h in zip(robots, hlist):
        match bot:
            case "RandoBot":
                sim.add_object(bots.RandoBot(mh=mh, loc=sim.random_empty_loc()))
            case "ReflexBot":
                sim.add_object(bots.ReflexBot(mh=mh, loc=sim.random_empty_loc()))
            case "ModelBot":
                sim.add_object(bots.ModelBot(mh=mh, loc=sim.random_empty_loc()))
            case "HillBot":
                if not goal_added:
                    goal = sim.add_object(bots.Goal(loc=sim.random_empty_loc()))
                    goal_added = True
                sim.add_object(
                    bots.HillBot(goal=goal, h=h, mh=mh, loc=sim.random_empty_loc())
                )
            case "UniBot":
                if not goal_added:
                    goal = sim.add_object(bots.Goal(loc=sim.random_empty_loc()))
                    goal_added = True
                map = sim.make_map()
                sim.add_object(
                    bots.UniBot(goal=goal, map=map, mh=mh, loc=sim.random_empty_loc())
                )
            case "AStarBot":
                if not goal_added:
                    goal = sim.add_object(bots.Goal(loc=sim.random_empty_loc()))
                    goal_added = True
                map = sim.make_map()
                sim.add_object(
                    bots.AStarBot(
                        goal=goal, map=map, h=h, mh=mh, loc=sim.random_empty_loc()
                    )
                )
            case _:
                print("Robot type unspecified or unknown, exiting")
                return False

    # Run simulation and output results in manner specified
    with Capturing() as raw:
        sim.run(max_iterations, show_each=True)
    match output_type:
        case "sequential":
            for frame in raw:
                print(frame)
        case "animate":
            for frame in animate(raw):
                time.sleep(0.05)
                print(frame)
        case "file":
            fileTime = time.strftime("%Y_%m_%d", time.localtime())
            wd = os.getcwd()
            with open(f"{wd}/Runs/{robots[0]}_{fileTime}.txt", "w") as file:
                for frame in raw:
                    file.write(frame)
        case "stats":
            for frame in raw:
                if not str.isspace(frame):
                    data = [
                        float(s)
                        for s in frame.split()
                        if s.replace(".", "", 1).isdigit()
                    ]
                    print(data)
            return (data[0], data[1])

        case _:
            print("Output type unspecified or unknown, exiting")


# Helper for capturing all text output to terminal and injecting into string
class Capturing(list):
    def __enter__(self):
        self._stdout = sys.stdout
        sys.stdout = self._stringio = StringIO()
        return self

    def __exit__(self, *args):
        self.extend(("\n" + self._stringio.getvalue()).split("*Tick*")[:-1])
        del self._stringio  # free up some memory
        sys.stdout = self._stdout


# Takes the text output of a program and turns it into
# an animated text string that overwrites itself, making it update smoothly.
# Contains abnormal levels of ANSI black magic
def animate(raw: list):
    render = []
    last = len(raw) - 1
    for i, frame in enumerate(raw):
        frame_lines = frame.splitlines()
        num_lines = len(frame_lines)
        if i != 0:
            prev_num_lines = len(raw[i - 1].splitlines())
            if prev_num_lines > num_lines:
                diff = prev_num_lines - num_lines
                frame_lines += [""] * diff
                num_lines += diff
        frame = "".join([f"{line}\033[K\n" for line in frame_lines])
        if i != last:
            frame += "\033[1A" * (num_lines + 1)
        render.append(frame)
    return render


run_robots(output_type="file", verbosity="debugging")
