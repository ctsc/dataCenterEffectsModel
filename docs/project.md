Final Project
CSC8840, Fall 2026
Dr. Xiaolin Hu
The final project is chosen from the following options or based on your own research work. See details
below.
1. Option 1: Extending HW2 – extend HW2 to a complete modeling and simulation project. A
major difference between the final project and homework is that the homework focuses only on
modeling while the final project is a complete project including problem statement, modeling,
experiment design, simulation results and analysis. In the final project, besides making the model
correct and robust (which is a basic requirement), you also need to describe what are your
modeling goals (e.g., you would like to study in what conditions the system will settle into a
stable oscillation of the sheep and grass population, or what are the max number of sheep a land
can sustain), how you will design your experiments, and then carry out simulations under various
parameter values and collect and analyze the simulation results. Note: depending on your specific
modeling goal, you may need to extend your HW2 model, e.g., defining different rules for the
sheep to move and see what impact they will make.
2. Option 2: Develop a system dynamics model to model the impact of data center on local
community/neighborhood. See a related conversation with ChatGPT in iCollege. Similar to the
Option 1, you will need to define your modeling goal, and design the model accordingly. After
the model is developed, design some experiments and analyze simulation results and draw some
conclusions. Note: Netlogo provides a tool for developing system dynamics models. Feel free to
use any other tools.
3. Option 3: Develop a data assimilation project based on the “microwave with broken display”
example discussed in the class. This project will include several parts: 1) develop a microwave
simulation model (the state transition function) and a measurement model that generates the LED
displays based on time (a simple GUI is preferred); 2) develop the particle filter-based data
assimilation algorithm; 3) carry out identical twin experiment to demonstrate the state estimation.
Note: discussions about the state transition model and measurement model can be found from the
“DataAssimilation_Tutorial.pptx” slides.
4. Option 4: Develop a data assimilation project based on the “25 PP elevator” example discussed
in the class. For simplicity, you may start from only one elevator. The measurement data can be
the elapsed time since the last event, i.e., the last visit of the elevator on the 7th floor (I would be
happy to have more discussions with you on the measurement model). Similar to the Option 3,
this project will include several parts: 1) develop an elevator simulation model (the state
transition function) and a measurement model; 2) develop the particle filter-based data
assimilation algorithm; 3) carry out identical twin experiment to demonstrate the state estimation
5. If you would like to carry out a project based on your own research work, talk to me to obtain an
approval.
By 11/15/2026 (Sunday), 11:59pm, submit a brief text description of your project topic, the scope
(complexity) of your project, and the M&S goals of your project through iCollege. On 11/16/2026, each
student will briefly describe their project as a preview for the final project. No slide is needed.
The final project includes a final presentation (including live demonstration) in the class and a final
project report. Both the presentation and project report will be graded, among which the presentation will
account for 60% and the project report will account for 40% of the final project score.
The presentation will be 14 minutes, among which about 6 minutes for PPT presentation, 6 minutes for
live demonstration, and 2 minutes for Q&A. You can roughly follow the project report outline provided at
the end of this document to organize your PPT presentation. Your live demonstration should include at
least two configurations that best demonstrate some “interesting” behaviors of your model. Your system
in demo is assumed to be at least 90% finished as compared to your final system.
The project report should follow the outline given at the end of this document. The project report will be
about 10-12 pages (Times New Roman, 12 font size, single space, and single column) excluding the cover
page and the reference page.
Submit the project report (pdf), PPT slide, and the developed model code to iCollege by 12/9/2025,
11:59pm. All three files should be named as “FinalProject_2026_XXX”, where XXX is your first name
initial plus last name. If your project is based on DEVSJAVA, package all your code into a package
hierarchy named “FinalProject2026.XXX”, where XXX is your first name initial plus last name.
Some extra notes:
• You need to demonstrate something in the class.
• You need to show some numerical analysis results in your presentation and final report.
• The experiment design and simulation results/analysis (under different parameter configurations)
are equally important as the model itself.
• A balance between complexity and quality should be achieved. A high quality (correct) model
with relatively low complexity will lead to better scores than a low quality model with high
complexity. For example, a high quality (correct, clean, fast) sheep-grass model is better than an
incorrect or low quality (e.g., generating strange behaviors, running extremely slow) wolvessheep‐grass model.
• You can use AI to help you to research the problem and to learn related topics. However, you You are required to
fully disclosure any AI use in your final project.
Project report outline (for Option 1 & 2)
• Cover page
• Problem statement – summary of the objectives of the project
• General Description of the System to be Studied
• Goals of the Modeling and Simulation Study
• The Simulation Model
o A diagram to show the model structure
o Explanation of operation
o Illustrative model code or pseudo code
o One or two snapshots of simulations
• Experimental design and how it serves to achieve the M&S goals (your design of the experiments
and how to carry out the experiments, e.g., what types of initial condition, input generators…
• Simulation results & analysis (show data and figures)
• Conclusions (including what you learned from this work)
• Future Work
• References