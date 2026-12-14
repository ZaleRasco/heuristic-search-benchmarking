### Written by Zale Rasco for COS 470 Assignment 1 - Search
### Heavily modified version of the py_simulator file provided to students
### All robot programs are found at the bottom of the file
### Date: 04/16/2023

from random import randint

from py_messages import MessageHandler
from py_symbol import SymbolGenerator

symgen = SymbolGenerator()


class WorldException(Exception):
    pass


class OutOfBounds(WorldException):
    pass


class LocationOccupied(WorldException):
    pass


class DirectionError(WorldException):
    pass


# I changed this one up a little bit, everything inherits messenger now.
# Less boilerplate this way
class Messenger:
    def __init__(self, mh=None):
        self.mh = MessageHandler() if mh is None else mh
        self.name = "MH"

    def msg(self, to_print):
        self.mh.msg(f"{self.name}: {to_print}")

    def dmsg(self, to_print):
        self.mh.dmsg(f"{self.name}: {to_print}")

    def vmsg(self, to_print):
        self.mh.vmsg(f"{self.name}: {to_print}")

    def vdmsg(self, to_print):
        self.mh.vdmsg(f"{self.name}: {to_print}")


class World(Messenger):
    empty_char = "."
    side_wall_char = "+"
    top_bottom_char = "+"
    directions = ["north", "east", "south", "west"]

    def __init__(self, mh=None, size=[10, 10], obs_count=0, obs_locs=None):
        super().__init__(mh)
        self.name = symgen.sym("World")
        self.size = size
        self.objects = []

        if obs_locs:
            self.add_obstacles(obs_locs)
        elif obs_count:
            self.add_random_obstacles(number=obs_count)

    def set_drawing_character(self, empty=None, side_wall=None, top_bottom=None):
        self.empty_char = empty if empty else World.empty_char
        self.side_wall_char = side_wall if side_wall else World.side_wall_char
        self.top_bottom_char = top_bottom if top_bottom else World.top_bottom_char

    def add_object(self, object):
        self.vdmsg(f"(adding object {object.name} at {object.loc})")
        object.world = self
        if not self.in_bounds(object.loc):
            raise OutOfBounds()
        elif not self.empty(object.loc):
            raise LocationOccupied()
        else:
            self.objects.append(object)
        return object

    def add_random_obstacle(self):
        return self.add_object(Obstacle(loc=self.random_empty_loc()))

    def add_random_obstacles(self, number=None, max=20, min=1):
        self.vdmsg(f"Adding {number} random obstacles")
        if number is None:
            number = randint(min, max)
        for i in range(number):
            self.add_random_obstacle()

    def delete_object(self, object):
        return self.remove_object(object)

    def remove_object(self, object):
        object = self.find_object(object)
        if not object:
            self.msg(f"attempted to remove {object.name}, not found")
            return None
        else:
            i = self.objects.index(object)
            self.objects = self.objects[0:i] + self.objects[i + 1 :]
            self.dmsg(f"removed {object.name}")
            return object

    def object_locations(self):
        return [obj.loc for obj in self.objects]

    def empty(self, loc):
        if not self.in_bounds(loc):
            return False
        else:
            for object in self.objects:
                if object.loc == loc:
                    return False
            return True

    def first_empty_loc(self):
        for i in range(self.size[0]):
            for j in range(self.size[1]):
                loc = [i, j]
                if self.empty(loc):
                    return loc
        self.msg("no empty locations")
        return None

    def random_empty_loc(self):
        for i in range(self.size[0] * self.size[1]):
            loc = [randint(1, self.size[0]), randint(1, self.size[0])]
            if self.empty(loc):
                return loc
        self.msg("can't find a random empty location!")
        return None

    def find_object(self, description):
        if type(description) == list:
            return self.find_object_by_loc(description)
        else:
            for obj in self.objects:
                if obj is description:
                    return obj
            return None

    def find_object_by_loc(self, loc):
        for obj in self.objects:
            if loc == obj.loc:
                return obj
        return None

    def find_goal(self):
        for obj in self.objects:
            if isinstance(obj, Goal):
                return obj
        return None

    def make_map(self):
        map = []
        for row in range(self.size[0]):
            out = []
            for col in range(self.size[1]):
                loc = [row + 1, col + 1]
                out.append(self.find_object(loc))
            map.append(out)
        return map

    def draw(self):
        render = f"{(self.size[1]+2)*(self.top_bottom_char)}\n"
        render = f"{render}{self.draw_rows(self.empty_char, self.side_wall_char)}"
        render = f"{render}{(self.size[1]+2)*(self.top_bottom_char)}"
        return render

    def draw_rows(self, empty, wall):
        out = ""
        for i in range(self.size[0]):
            out = f"{out}{wall}{self.draw_row(i+1, empty)}{wall}\n"
        return out

    def draw_row(self, row, empty):
        out = ""
        for col in range(self.size[1]):
            obj = self.find_object([row, col + 1])
            if obj:
                out = f"{out}{obj.icon()}"
            else:
                out = f"{out}{empty}"
        return out

    # Note: we're going w/ row,column rather than x,y now:
    def next_loc(self, loc, direction):
        if direction == "north":
            return [loc[0] - 1, loc[1]]
        elif direction == "south":
            return [loc[0] + 1, loc[1]]
        elif direction == "east":
            return [loc[0], loc[1] + 1]
        elif direction == "west":
            return [loc[0], loc[1] - 1]
        else:
            raise DirectionError()

    def in_bounds(self, loc):
        (x, y) = loc
        (max_x, max_y) = self.size
        return False if x < 1 or y < 1 or x > max_x or y > max_y else True

    def opposite(self, direction):
        if direction == "north":
            return "south"
        elif direction == "south":
            return "north"
        elif direction == "east":
            return "west"
        elif direction == "west":
            return "east"
        else:
            raise DirectionError()

    def clockwise(self, direction):
        if direction == "north":
            return "east"
        elif direction == "south":
            return "west"
        elif direction == "east":
            return "south"
        elif direction == "west":
            return "north"
        else:
            raise DirectionError()

    def counterclockwise(self, direction):
        return self.opposite(self.clockwise(direction))


class Simulator(Messenger):
    def __init__(self, mh=None, size=[10, 10], delay=0.5, obs_count=0, obs_locs=None):
        super().__init__(mh)
        self.name = symgen.sym("Sim")
        self.time = 0
        self.delay = delay
        self.world = World(mh=mh, size=size, obs_count=obs_count, obs_locs=obs_locs)

    def set_drawing_character(self, empty=None, side_wall=None, top_bottom=None):
        self.world.set_drawing_character(
            empty=empty, side_wall=side_wall, top_bottom=top_bottom
        )

    def add_object(self, loc_or_obj):
        return self.world.add_object(loc_or_obj)

    def add_random_obstacle(self):
        return self.world.add_random_obstacle()

    def add_random_obstacles(self, number=None, max=20, min=1):
        return self.world.add_random_obstacles(number=number, max=max, min=min)

    def delete_object(self, object):
        self.world.delete_object(object)

    def remove_object(self, object):
        self.world.delete_object(object)

    def empty(self, loc):
        return self.world.empty(loc)

    def first_empty_loc(self):
        return self.world.first_empty_loc()

    def random_empty_loc(self):
        return self.world.random_empty_loc()

    def find_object(self, description):
        return self.world.find_object(description)

    def make_map(self):
        return self.world.make_map()

    def clock_tick(self):
        self.vdmsg(f"Performing clock tick {self.time + 1}")
        self.time += 1
        inactivity = True
        for object in self.world.objects:
            if isinstance(object, Robot):
                inactivity = object.clock_tick() and inactivity
            elif object.clock_tick():
                return False
        if inactivity:
            return False
        else:
            return True

    def run(self, ticks=1, show_each=False):
        self.vdmsg(f"Running for {ticks} ticks...")
        for i in range(ticks):
            if show_each:
                print(self.world.draw())
            escape = not self.clock_tick()
            print("*Tick*")
            if escape:
                return


class Object(Messenger):
    def __init__(self, mh=None, loc=[1, 1], dir="north", icon="🟪"):
        super().__init__(mh)
        self.name = symgen.sym("GenericObj")
        self.loc = loc
        self.dir = dir
        self.icon_char = icon
        self.world = None

    def clock_tick(self):
        pass

    def icon(self):
        return self.icon_char


class Obstacle(Object):
    def __init__(self, mh=None, loc=[1, 1], icon="🟫", dir="north"):
        super().__init__(mh=mh, loc=loc, icon=icon, dir=dir)
        self.name = symgen.sym("Obstacle")


class Goal(Object):
    def __init__(self, mh=None, loc=[1, 1], icon="⭐️", dir="north"):
        super().__init__(mh=mh, loc=loc, icon=icon, dir=dir)
        self.name = symgen.sym("Goal")


class Robot(Object):
    commands = {
        "nop": "do_nop",
        "forward": "do_move_forward",
        "backward": "do_move_backward",
        "left": "do_move_left",
        "right": "do_move_right",
        "turn_right": "do_clockwise",
        "turn_left": "do_counterclockwise",
        "move_random": "do_move_random",
    }
    percepts = {
        "front_sensor": "forward_sensor",
        "front_bump": "front_bump_sensor",
        "rear_bump": "rear_bump_sensor",
        "right_bump": "right_bump_sensor",
        "left_bump": "left_bump_sensor",
    }
    max_inactive = 10

    def __init__(self, mh=None, loc=[1, 1], dir="north"):
        super().__init__(mh=mh, loc=loc, dir=dir)
        self.name = symgen.sym("GenericBot")
        self.percept = None
        self.next_action = None
        self.prev_action = None
        self.prev_action_success = None
        self.inactive_counter = 0

    def calculate_percept(self):
        self.vdmsg("Calculating percept")
        percept = {}
        for sensor in Robot.percepts:
            result = eval(f"self.{Robot.percepts[sensor]}()")
            self.vdmsg(f"({sensor} value: {result})")
            percept.update({sensor: result})
        self.percept = percept
        return percept

    def icon(self):
        if self.dir == "north":
            return "👆"
        elif self.dir == "south":
            return "👇"
        elif self.dir == "east":
            return "👉"
        elif self.dir == "west":
            return "👈"
        else:
            return "❓"

    def clock_tick(self):
        self.calculate_percept()
        self.next_action = self.agent_program(self.percept)
        self.take_action()
        if not self.prev_action_success:
            self.inactive_counter += 1
            if self.inactive_counter >= self.max_inactive:
                self.dmsg(f"inactive for {self.max_inactive} ticks, notifying sim")
                return True
            else:
                self.dmsg(f"inactive for {self.inactive_counter} ticks")

        else:
            self.inactive_counter = 0
        return False

    def agent_program(self, percept):
        self.msg("agent_program not defined")
        return "nop"

    def forward_sensor(self):
        if self.world.empty(self.world.next_loc(self.loc, self.dir)):
            return False
        else:
            return True

    def front_bump_sensor(self):
        return self.bump_sensor("forward", self.dir)

    def rear_bump_sensor(self):
        return self.bump_sensor("backward", self.world.opposite(self.dir))

    def left_bump_sensor(self):
        return self.bump_sensor("left", self.world.counterclockwise(self.dir))

    def right_bump_sensor(self):
        return self.bump_sensor("right", self.world.clockwise(self.dir))

    def bump_sensor(self, which, direction):
        return (
            self.prev_action == which
            and not self.prev_action_success
            and not self.world.empty(self.world.next_loc(self.loc, direction))
        )

    # Action methods:
    def take_action(self):
        if self.next_action not in Robot.commands:
            self.msg(f"action {self.next_action} is unknown, doing nop")
            self.next_action = "nop"
            self.prev_action_success = False
        else:
            method = Robot.commands[self.next_action]
            self.msg(f"Performing action {self.next_action}")
            self.vdmsg(f"(calling method: {method})")
            self.prev_action_success = eval(f"self.{method}()")

        self.prev_action = self.next_action
        self.next_action = None
        return self.prev_action_success

    # actions implementation:
    def do_nop(self):
        return False

    def do_move_forward(self):
        world = self.world
        return self.move(world.next_loc(self.loc, self.dir))

    def do_move_backward(self):
        world = self.world
        return self.move(world.next_loc(self.loc, world.opposite(self.dir)))

    def do_move_left(self):
        world = self.world
        return self.move(world.next_loc(self.loc, world.counterclockwise(self.dir)))

    def do_move_right(self):
        world = self.world
        return self.move(world.next_loc(self.loc, world.clockwise(self.dir)))

    def do_move_random(self):
        match randint(1, 4):
            case 1:
                return self.do_move_forward()
            case 2:
                return self.do_move_backward()
            case 3:
                return self.do_move_left()
            case 4:
                return self.do_move_right()

    def move(self, loc):
        if not self.world.empty(loc):
            self.msg(f"Tried and failed to move to {loc}")
            return False
        else:
            self.loc = loc
            self.msg(f"Moving to {loc}.")
            return True

    def do_clockwise(self):
        self.dir = self.world.clockwise(self.dir)
        self.msg(f"Turning right to {self.dir}.")
        return True

    def do_counterclockwise(self):
        self.dir = self.world.counterclockwise(self.dir)
        self.msg(f"Turning left to {self.dir}.")
        return True


# Added move_random into the default commands for a robot
# Only use for the hillclimber, but still nice
class RandoBot(Robot):
    def __init__(self, loc=[1, 1], dir="north", mh=None):
        super().__init__(loc=loc, dir=dir, mh=mh)
        self.name = symgen.sym("RandoBot")

    def agent_program(self, percept):
        self.next_action = "move_random"

        self.vdmsg(f"Decided next action is {self.next_action}")
        return self.next_action


# Simple bot, just goes forward and then goes right
# Sticks into first corner it finds
class ReflexBot(Robot):
    def __init__(self, loc=[1, 1], dir="north", mh=None):
        super().__init__(loc=loc, dir=dir, mh=mh)
        self.name = symgen.sym("ReflexBot")

    def agent_program(self, percept):
        # If forward is clear, go forward
        if not percept["front_sensor"]:
            self.next_action = "forward"
        # Else go right
        else:
            self.next_action = "right"

        self.vdmsg(f"Decided next action is {self.next_action}")
        return self.next_action


# Goes forward and right, but remembers if it worked
class ModelBot(Robot):
    def __init__(self, loc=[1, 1], dir="north", mh=None):
        super().__init__(loc=loc, dir=dir, mh=mh)
        self.name = symgen.sym("ModelBot")
        self.attempted_right = False
        self.corner_flag = []

    def agent_program(self, percept):
        # If forward is clear, go forward
        if self.corner_flag:
            self.attempted_right = False
            self.next_action = self.corner_flag.pop()
        if not percept["front_sensor"]:
            self.next_action = "forward"
            self.attempted_right = False
        # Else go right
        elif not self.attempted_right:
            self.next_action = "right"
            self.attempted_right = True
        else:
            self.corner_flag = ["move_forward", "turn_right", "turn_left"]

        self.vdmsg(f"Decided next action is {self.next_action}")
        return self.next_action


# Moves based on the provided heuristic function
# also moves randomly sometimes to get around tricky spots
class HillBot(Robot):
    def __init__(self, goal, h, loc=[1, 1], dir="north", mh=None):
        super().__init__(loc=loc, dir=dir, mh=mh)
        self.name = symgen.sym("HillBot")
        self.goal = goal.loc
        self.h_array = []
        self.h = h

    def agent_program(self, percept):
        # Decide action based on heuristic of front tile:
        h = self.front_heuristic()
        self.vdmsg(f"h_array: {self.h_array}")

        # if we are at the goal already do nothing
        if h == 0:
            self.next_action = "nop"
        # else if we haven't checked all neighbor tiles, do that
        elif len(self.h_array) < 4:
            self.h_array.append(h)
            self.next_action = "turn_right"
        # if we have, move randomly some amount of the time to get around corners
        elif randint(1, 6) == 6:
            self.next_action = "move_random"
            self.h_array = []
        # else, find the best tile that we looked at and go to that one
        elif h == min(self.h_array):
            if not percept["front_sensor"]:
                self.next_action = "forward"
                self.h_array = []
            else:
                self.next_action = "nop"
        else:
            self.next_action = "turn_right"

        self.vdmsg(f"Decided next action is {self.next_action}")
        return self.next_action

    # Calculates heuristic of tile in front
    def front_heuristic(self):
        site = self.world.next_loc(self.loc, self.dir)
        # zero if goal
        if site == self.goal:
            return 0
        # infinity if obstacle
        if not self.world.empty(site):
            return float("inf")
        # else use taxi or euclid
        else:
            if self.h == "taxi":
                return HillBot.taxi_distance(site, self.goal)
            elif self.h == "euclid":
                return HillBot.euclid_distance(site, self.goal)

    def taxi_distance(a, b):
        return sum(abs(y - x) for x, y in zip(a, b))

    def euclid_distance(a, b):
        squared_dist = sum((x - y) ** 2 for x, y in zip(a, b))
        return round((squared_dist) ** 0.5, 2)


# Moves based on the path generated by a uniform search algorithm
# Takes a map on instance creation, doesn't look at the world state ever again
class UniBot(Robot):
    def __init__(self, goal, map, loc=[1, 1], dir="north", mh=None):
        super().__init__(loc=loc, dir=dir, mh=mh)
        self.name = symgen.sym("UniBot")
        self.goal = [goal.loc[0] - 1, goal.loc[1] - 1]
        map[loc[0] - 1][loc[1] - 1] = self
        self.map = map
        self.path = False

    def agent_program(self, percept):
        # If we have a path, follow it
        if self.path:
            # direction of our next movement
            next = UniBot.convert_offset(self.path[0])

            # If we are lined up, great! Otherwise turn to face the right way
            if self.dir == next:
                if not percept["front_sensor"]:
                    self.next_action = "forward"
                    self.path.pop(0)
                else:
                    self.next_action = "nop"

            else:
                self.next_action = self.get_turning_direction(next)

        # If we don't have one, make a path
        elif self.path is False:
            # First call the search method, which returns the ending node
            # start_time = time.time()
            (search_root, total_expanded) = self.search()
            # end_time = time.time()
            self.msg(f"{self.name}: expanded {total_expanded} nodes")
            # print(f"{self.name}: runtime of search was
            # {round(end_time-start_time, 4)}")
            # Then turn this chain of nodes into an actual path that can be followed
            self.path = UniBot.make_path(search_root)
            # self.msg(f"Total length of path is {len(self.path)}")

        # Otherwise, an empty path means no path
        else:
            self.msg("No path")
            self.next_action = "nop"

        self.vdmsg(f"Decided next action is {self.next_action}")
        return self.next_action

    # Basic uniform search
    def search(self):
        total_expanded = 0
        frontier = [self.find_start()]
        while frontier:
            next = self.cheapest(frontier)
            if next.coords == self.goal:
                return (next, total_expanded)
            frontier.remove(next)
            neighbors = self.make_neighbors(next)
            total_expanded += len(neighbors)
            frontier.extend(neighbors)
        return (None, total_expanded)

    def cheapest(self, frontier):
        return min(frontier[::-1], key=lambda node: node.cost, default=None)

    def find_start(self):
        start_node = None
        for i, row in enumerate(self.map):
            for j, obj in enumerate(row):
                if obj == self:
                    start_node = Node((i, j))
                    self.map[i][j] = start_node
        return start_node

    def make_neighbors(self, node):
        neighbors = []
        (x, y) = node.coords
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            pos = [x + dx, y + dy]
            if self.empty(pos):
                new = Node(pos, parent=node)
                neighbors.append(new)
                self.map[x + dx][y + dy] = new
        return neighbors

    def empty(self, c):
        (x, y) = c
        if (0 <= x < len(self.map[0])) and (0 <= y < len(self.map[1])):
            if not isinstance(self.map[x][y], (Obstacle, Node)):
                return True
        return False

    # Makes a path out of the final node in a chain
    def make_path(end):
        if end is None:
            return None
        current = end
        path = []
        while current.parent is not None:
            (x, y) = current.parent.coords
            (x_, y_) = current.coords
            path.append((x - x_, y - y_))
            current = current.parent
        path.reverse()
        return path

    # Use a dictionary to lookup the text equivalent of a coord offset
    def convert_offset(c):
        offset_map = {
            (1, 0): "north",
            (-1, 0): "south",
            (0, 1): "west",
            (0, -1): "east",
        }
        return offset_map.get(c, None)

    # Use a dictionary to decide which way to turn
    def get_turning_direction(self, desired_dir):
        direction_map = {
            ("north", "east"): "turn_right",
            ("north", "west"): "turn_left",
            ("east", "south"): "turn_right",
            ("east", "north"): "turn_left",
            ("south", "west"): "turn_right",
            ("south", "east"): "turn_left",
            ("west", "north"): "turn_right",
            ("west", "south"): "turn_left",
        }
        # If the pair is not in the map, return turn_right by default
        return direction_map.get((self.dir, desired_dir), "turn_right")


# Just like UniBot, but the search algorithm includes a heuristic, ie. A*
# Takes a map on instance creation, doesn't look at the world state ever again
class AStarBot(UniBot):
    def __init__(self, goal, map, h, loc=[1, 1], dir="north", mh=None):
        super().__init__(goal=goal, map=map, loc=loc, dir=dir, mh=mh)
        self.name = symgen.sym("AStarBot")
        self.h = h

    # Addition of heuristic to the cheapest search
    def cheapest(self, frontier):
        return min(
            frontier, key=lambda node: node.cost + self.heuristic(node), default=None
        )

    def heuristic(self, node):
        if self.h == "taxi":
            return HillBot.taxi_distance(node.coords, self.goal)
        elif self.h == "euclid":
            return HillBot.euclid_distance(node.coords, self.goal)
        else:
            return 0


# Helper tool for the search algorithms in UniBot and AStarBot
class Node:
    def __init__(self, coords, parent=None):
        self.coords = coords
        self.parent = parent
        self.cost = (parent.cost + 1) if parent else 0
