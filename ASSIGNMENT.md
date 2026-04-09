# Homework 5: A Language for Competitive Programming (200 pts)

For the final code homework of this course, you need to design and implement a system
for more concisely expressing solutions to codeforces homeworks.
You can pick the kind of problems that you would like to focus on, and your system
should automatically apply the optimizations necessary to solve them efficiently.

The homework consists of two parts:
- Part A: scope and design of your solution, due 17 April at 21:00.
- Part B: implementation and documentation of your solution, due 15 May at 21:00.

Your system should be a language for expressing problem solutions.
This may be:
- A compiler that takes the solution and converts it to a different programming language
  or compiles it to machine code.
- An interpreter that takes the solution and runs it directly.
- A DSL that allows the solution to be embedded in an existing language.

Please note: a library of helper functions and classes is _not_ sufficient.
Whatever your approach is, it should take some burden of choice off the user by
analyzing the solution for what optimizations can be applied to it.

Unlike previous code homeworks, you do not need to write your solution in Kotlin.

You may request to work in pairs, though if your request is granted,
the expected results will be scaled accordingly.

## Part A: Proposal (50 pts)

**Deadline: Friday, April 17, 21:00**

Pick a specific type of competitive programming problem and design a way to
express solutions to many such problems. Your proposal should include:

1. **Problem class.** What type of problems does your tool target?
   Give five links to CodeForces problems that you will support.
2. **Approach.** What analysis will your tool perform, and what optimizations
   will it make for the user?  How will it do this?
3. **Example solutions.** What will the solutions look like for the problems you picked?
   Show example code for the five problems you selected.  (It is fine if these look
   somewhat different in your final implementation.)

Your proposal will be graded and you will get feedback on whether your idea is
too simple, reasonable, or overambitious.

See the lecture for an example of what such a system might look like.

## Part B: Implementation (150 pts)

**Deadline: Friday, May 15, 21:00**

Implement your design from Part A and use it to solve the problems you selected.
In your solution, submit:
1. **Working implementation.** Your tool should be runnable and functional.
2. **Documentation.** It should be possible to use your tool without having to
   dig into its source code.  Make sure to include instructions both on writing
   solutions and on running the tool.
3. **Solutions.** Actual solutions to the Codeforces problems you selected in
   Part A, that can be processed by your tool.
4. **Tests.** Automated tests that verify your tool works correctly.
5. **Report.** A writeup covering:
   - How the final design differs from your Part A proposal and why.
   - What limitations you impose on the solutions.
   - What extra features or capabilities you added beyond the original plan.
