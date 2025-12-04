from ortools.sat.python import cp_model
from dataclasses import dataclass, field

def maximize():
    model = cp_model.CpModel()

    # x can take values between 0 and 10
    x = model.NewIntVar(0, 10, "x")
    # y can take values 0 or 1 (Boolean)
    y = model.NewBoolVar("y")
    # z can take values from -5 to 5
    z = model.NewIntVar(-5, 5, "z")

    # Example constraints:
    model.Add(x + z <= 7)
    model.Add(x - 2 * z == 3)
    model.Add(y == 1)  # force y to be true

    # Maximize x + z
    model.Maximize(x + z)
    # or minimize:
    # model.Minimize(x + z)

    solver = cp_model.CpSolver()
    status = solver.Solve(model)

    print(f"== MODEL ==\n{model}")
    if status == cp_model.OPTIMAL or status == cp_model.FEASIBLE:
        print("Solution found:")
        print("x =", solver.Value(x))
        print("y =", solver.Value(y))
        print("z =", solver.Value(z))
    else:
        print("No solution.")


def scheduling():
    # scheduling with cumulative resource usage
    model = cp_model.CpModel()

    # Task durations
    durations = [3, 4, 2]
    # Start times
    starts = [model.NewIntVar(0, 10, f"start_{i}") for i in range(3)]
    # End times
    ends = [model.NewIntVar(0, 10, f"end_{i}") for i in range(3)]

    # Link start + duration = end
    for i in range(3):
        model.Add(ends[i] == starts[i] + durations[i])

    # No overlap → use AddNoOverlap with intervals
    intervals = [
        model.NewIntervalVar(starts[i], durations[i], ends[i], f"interval_{i}")
        for i in range(3)
    ]

    # For 1 resource it's simply "no overlap" of the tasks
    # model.AddNoOverlap(intervals)

    # Resource constraints
    # Demands, say each one only uses 1 resource at a time
    demands = [1, 1, 1]

    # Capacity of resources
    capacity = 2

    # Add cumulative constraint
    model.AddCumulative(intervals, demands, capacity)

    # Objective: minimize makespan (last task finishing)
    makespan = model.NewIntVar(0, 10, "makespan")
    model.AddMaxEquality(makespan, ends)
    model.Minimize(makespan)

    # Solve
    solver = cp_model.CpSolver()
    status = solver.Solve(model)

    print(f"== MODEL ==\n{model}")
    if status == cp_model.OPTIMAL:
        print("Optimal schedule:")
        for i in range(3):
            print(f"Task {i}: start={solver.Value(starts[i])}, end={solver.Value(ends[i])}")
        print("Makespan =", solver.Value(makespan))


def scheduling2():
    # scheduling with specific resources
    model = cp_model.CpModel()

    @dataclass
    class Task:
        start: cp_model.IntVar
        duration: int
        end: cp_model.IntVar
        resources: list[cp_model.BoolVarT] = field(default_factory=list)
        intervals: list[cp_model.IntervalVar] = field(default_factory=list)

    task_1 = Task(
        start=model.NewIntVar(0, 10, f"task_1_start"),
        duration=3,
        end=model.NewIntVar(0, 10, f"task_1_end"),
    )
    task_1.resources = [
        model.NewBoolVar("task_1_res_0"),
        model.NewBoolVar("task_1_res_1"),
    ]
    task_1.intervals = [
        model.NewOptionalIntervalVar(task_1.start, task_1.duration, task_1.end, task_1.resources[0], "task_1_interval_res_0"),
        model.NewOptionalIntervalVar(task_1.start, task_1.duration, task_1.end, task_1.resources[1], "task_1_interval_res_1"),
    ]
                    
    task_2 = Task(
        start=model.NewIntVar(0, 10, f"task_2_start"),
        duration=4,
        end=model.NewIntVar(0, 10, f"task_2_end"),
    )
    task_2.resources = [
        model.NewBoolVar("task_2_res_0"),
        model.NewBoolVar("task_2_res_1"),
    ]
    task_2.intervals = [
        model.NewOptionalIntervalVar(task_2.start, task_2.duration, task_2.end, task_2.resources[0], "task_2_interval_res_0"),
        model.NewOptionalIntervalVar(task_2.start, task_2.duration, task_2.end, task_2.resources[1], "task_2_interval_res_1"),
    ]

    task_3 = Task(
        start=model.NewIntVar(0, 10, f"task_3_start"),
        duration=2,
        end=model.NewIntVar(0, 10, f"task_3_end"),
    )
    task_3.resources = [
        model.NewBoolVar("task_3_res_0"),
        model.NewBoolVar("task_3_res_1"),
    ]
    task_3.intervals = [
        model.NewOptionalIntervalVar(task_3.start, task_3.duration, task_3.end, task_3.resources[0], "task_3_interval_res_0"),
        model.NewOptionalIntervalVar(task_3.start, task_3.duration, task_3.end, task_3.resources[1], "task_3_interval_res_1"),
    ]

    # start + duration = end
    model.Add(task_1.end == task_1.start + task_1.duration)
    model.Add(task_2.end == task_2.start + task_2.duration)
    model.Add(task_3.end == task_3.start + task_3.duration)

    # Use only one resource per task
    model.Add(sum(task_1.resources) == 1)
    model.Add(sum(task_2.resources) == 1)
    model.Add(sum(task_3.resources) == 1)

    # Resources can only handle one task at a time
    model.AddNoOverlap([
        task_1.intervals[0],
        task_2.intervals[0],
        task_3.intervals[0],
    ])
    model.AddNoOverlap([
        task_1.intervals[1],
        task_2.intervals[1],
        task_3.intervals[1],
    ])

    # Special constraints
    model.Add(task_1.start == 1)
    model.Add(task_2.start == 3)
    # task_1 and task_2 must use the same resource
    # model.Add(task_1.resources[0] == task_2.resources[0])
    # model.Add(task_1.resources[1] == task_2.resources[1])

    # Objective: minimize makespan (last task finishing)
    makespan = model.NewIntVar(0, 10, "makespan")
    model.AddMaxEquality(makespan, [task_1.end, task_2.end, task_3.end])
    model.Minimize(makespan)

    # Solve
    solver = cp_model.CpSolver()
    status = solver.Solve(model)

    print(f"== MODEL ==\n{model}")
    if status == cp_model.OPTIMAL:
        print("Optimal schedule:")
        print(f"Task 1: start={solver.Value(task_1.start)}, end={solver.Value(task_1.end)} resources={[solver.Value(r) for r in task_1.resources]}")
        print(f"Task 2: start={solver.Value(task_2.start)}, end={solver.Value(task_2.end)} resources={[solver.Value(r) for r in task_2.resources]}")
        print(f"Task 3: start={solver.Value(task_3.start)}, end={solver.Value(task_3.end)} resources={[solver.Value(r) for r in task_3.resources]}")
        print("Makespan =", solver.Value(makespan))


def equation():
    # Create the model.
    model = cp_model.CpModel()

    # Define the variables.
    # Each letter is a single digit.
    C = model.NewIntVar(0, 9, 'C')
    P = model.NewIntVar(0, 9, 'P')
    I = model.NewIntVar(0, 9, 'I')
    S = model.NewIntVar(0, 9, 'S')
    F = model.NewIntVar(0, 9, 'F')
    U = model.NewIntVar(0, 9, 'U')
    N = model.NewIntVar(0, 9, 'N')

    # We also need to specify that the first letter of a number can't be zero.
    model.Add(C != 0)
    model.Add(I != 0)
    model.Add(F != 0)

    letters = [C, P, I, S, F, U, N]
    model.AddAllDifferent(letters)
    model.Add(10 * C + P + 10 * I + S == 100 * F + 10 * U + N)

    # Create a solver and solve the model.
    solver = cp_model.CpSolver()
    status = solver.Solve(model)

    print(f"== MODEL ==\n{model}")
    # Print the solution.
    if status == cp_model.OPTIMAL or status == cp_model.FEASIBLE:
        print('Solution found:')
        print(f'C = {solver.Value(C)}')
        print(f'P = {solver.Value(P)}')
        print(f'I = {solver.Value(I)}')
        print(f'S = {solver.Value(S)}')
        print(f'F = {solver.Value(F)}')
        print(f'U = {solver.Value(U)}')
        print(f'N = {solver.Value(N)}')
        print(f'  {solver.Value(C)}{solver.Value(P)}')
        print(f'+ {solver.Value(I)}{solver.Value(S)}')
        print('-----')
        print(f' {solver.Value(F)}{solver.Value(U)}{solver.Value(N)}')
    else:
        print('No solution found.')


def min_max_equality():
    model = cp_model.CpModel()

    # Example variables (e.g., sums for assignments)
    assignments = [model.NewIntVar(3, 10, f'ass_{i}') for i in range(3)]

    # Create target vars for min and max
    min_val = model.NewIntVar(0, 10, 'min_val')
    max_val = model.NewIntVar(0, 10, 'max_val')

    # Add constraints
    model.AddMinEquality(min_val, assignments)
    model.AddMaxEquality(max_val, assignments)

    # Objective: Minimize the spread (max - min)
    model.Minimize(max_val - min_val)

    solver = cp_model.CpSolver()
    status = solver.Solve(model)

    if status == cp_model.OPTIMAL:
        print(f'Min: {solver.Value(min_val)}, Max: {solver.Value(max_val)} ')

# maximize()
# scheduling()
scheduling2()
# equation()
# min_max_equality()
