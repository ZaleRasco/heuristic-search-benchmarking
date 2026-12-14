### Written by Zale Rasco for COS 470 Assignment 1 - Search
### "Search in another domain" -> traveling salesman problem
### Cities of Maine with road connections of random length between 1 and 1000 miles
### Date: 04/16/2023

import os
import random
import sys


# Simple class for use in the problem, most important part is
# the tour list, which contains the tour up to that node
class Node:
    def __init__(self, parent=None, tour=[], cost=0, h=0):
        self.parent = parent
        self.tour = tour
        self.cost = cost
        self.h = h


# Basic uniform search algorithm
def uniform_search(start, cities, roads):
    count = 0
    frontier = [start]
    while frontier:
        next = Node(cost=float("inf"))
        for node in frontier[::-1]:
            if node.cost < next.cost:
                next = node
        frontier.remove(next)
        if len(next.tour) == len(cities) + 1:
            return (next, count)
        frontier.extend(make_neighbors(next, cities, roads))
        count += 1
    return None


# Given a node, expands the neighbors of that node with the possible continuations
# of the tour
def make_neighbors(origin, cities, roads):
    neighbors = []
    most_recent = origin.tour[-1]
    missing = list(set(cities) - set(origin.tour))
    if missing:
        for city in missing:
            new_tour = origin.tour.copy()
            new_tour.append(city)
            new_cost = origin.cost + roads[most_recent][city]
            neighbors.append(Node(parent=origin, tour=new_tour, cost=new_cost))
    else:
        new_tour = origin.tour.copy()
        new_tour.append(cities[0])
        new_cost = origin.cost + roads[most_recent][cities[0]]
        neighbors.append(Node(parent=origin, tour=new_tour, cost=new_cost))
    return neighbors


# Basic A* search, same as uniform with extra node.h in when minimizing cost
def astar_search(start, cities, roads):
    count = 0
    frontier = [start]
    while frontier:
        next = Node(cost=float("inf"))
        for node in frontier[::-1]:
            if node.cost + node.h < next.cost + next.h:
                next = node
        frontier.remove(next)
        if len(next.tour) == len(cities) + 1:
            return (next, count)
        frontier.extend(make_neighbors_h(next, cities, roads))
        count += 1
    return None


# Adapted make_neighbors for use in the A* search
def make_neighbors_h(origin, cities, roads):
    neighbors = []
    current = origin.tour[-1]
    missing = list(set(cities) - set(origin.tour))
    if missing:
        for next_city in missing:
            new_tour = origin.tour.copy()
            new_tour.append(next_city)
            new_cost = origin.cost + roads[current][next_city]
            h = min([roads[next_city][x] for x in missing if x != next_city], default=0)
            neighbors.append(Node(parent=origin, tour=new_tour, cost=new_cost, h=h))
    else:
        new_tour = origin.tour.copy()
        new_tour.append(cities[0])
        new_cost = origin.cost + roads[current][cities[0]]
        neighbors.append(Node(parent=origin, tour=new_tour, cost=new_cost))
    return neighbors


# Runs the salesman search
def run(searchtype, size, verbose):
    if not verbose:
        sys.stdout = open(os.devnull, "w")
    print("\n-------------------------------------\n")

    city_names = [
        "Portland",
        "Lewiston",
        "Bangor",
        "South Portland",
        "Auburn",
        "Biddeford",
        "Sanford",
        "Saco",
        "Westbrook",
        "Augusta",
        "Waterville",
        "Brewer",
        "Bath",
        "Ellsworth",
        "Presque Isle",
        "Old Town",
        "Caribou",
        "Rockland",
        "Belfast",
        "Gardiner",
        "Calais",
        "Hallowell",
        "Eastport",
    ]

    cities = random.sample(city_names, size)
    random.shuffle(cities)

    print("List of road connections: ")
    roads = {}
    for current in cities:
        keys = [x for x in cities if x != current]
        distances = {}
        for other_city in keys:
            if other_city in roads:
                distances[other_city] = roads[other_city][current]
            else:
                distances[other_city] = random.randint(1, 1000)
        roads[current] = distances
        print(f"{current} -> {distances}")

    uni_count = 0
    astar_count = 0
    if searchtype in ("uniform", "both"):
        print("\nRunning uniform search...")
        (result, uni_count) = uniform_search(Node(tour=[cities[0]]), cities, roads)
        print(
            f"Found minimal tour after {uni_count} nodes, with total distance "
            f"{result.cost}:\n{' -> '.join(city for city in result.tour)}"
        )
    if searchtype in ("astar", "both"):
        print("\nRunning A* search...")
        (result, astar_count) = astar_search(Node(tour=[cities[0]]), cities, roads)
        print(
            f"Found minimal tour after {astar_count} nodes, with total distance "
            f"{result.cost}:\n{' -> '.join(city for city in result.tour)}"
        )
    sys.stdout = sys.__stdout__
    return (uni_count, astar_count)


# Expanded function to run multiple salesman problems and calculate their performance
def salesman(searchtype, size, verbose, reps):
    uni = []
    astar = []
    for i in range(reps):
        (uni_count, astar_count) = run(searchtype, size, verbose)
        if verbose:
            print(
                f"\nExpanded nodes for uniform search: {uni_count}"
                f"\nExpanded nodes for A* search: {astar_count}"
            )
        uni.append(uni_count)
        astar.append(astar_count)
    print(
        f"\nMean of total expanded nodes for uniform search: {sum(uni)/len(uni)}"
        f"\nMean of total expanded nodes for A* search: {sum(astar)/len(astar)}"
    )
