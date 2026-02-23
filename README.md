🏭 Factory Production Queue Simulator

A production-oriented queueing theory simulator built with Python and
Streamlit, designed to analyze congestion, bottlenecks, blocking
behavior, system saturation and throughput in manufacturing
environments.

This project transforms classical queueing theory into a production
engineering decision-support tool.

------------------------------------------------------------------------

📌 Important Acknowledgment

This project is strongly based on and inspired by the following
repository:

https://github.com/AbdeltwabMF/queueing-modelsim

The deterministic and stochastic queue implementations were adapted and
extended from that foundational work, with improvements in:

-   Visualization layer
-   Dashboard integration
-   Layout redesign
-   Plot aggregation (grid format)
-   UI restructuring
-   Production-focused interpretation

Full credit for the original modeling structure belongs to the
repository above.

------------------------------------------------------------------------

🎯 Project Objective

Modern production systems — such as assembly lines, inspection stations,
machining cells and packaging units — behave as queueing systems.

This application allows you to:

-   Model item arrivals into production stations
-   Configure processing rates
-   Define finite buffer capacity (WIP limits)
-   Simulate blocking/loss mechanisms
-   Evaluate congestion and utilization
-   Visualize system dynamics over time

------------------------------------------------------------------------

🧮 Supported Queueing Models

  Model     Description
  --------- ---------------------------------------------------------
  D/D/1/K   Deterministic arrivals and service with finite capacity
  M/M/1     Poisson arrivals, exponential service, infinite buffer
  M/M/1/K   Single server with finite capacity
  M/M/c     Multiple parallel servers
  M/M/c/K   Parallel servers with finite total capacity

------------------------------------------------------------------------

📊 Deterministic Dashboard (D/D/1/K)

The deterministic model includes a multi-plot dashboard rendered in a
single grid layout:

-   Items in system over time
-   Queue waiting time per item
-   Total time in system per item
-   Departure time of each item
-   Blocked/lost items due to capacity
-   Arrival timeline

All plots are displayed simultaneously in a structured figure layout.

------------------------------------------------------------------------

⚙️ Installation

Clone the repository:

    git clone <your-repository-url>
    cd <your-project-folder>

Install dependencies:

    pip install -r requirements.txt

Run the application:

    streamlit run app.py

------------------------------------------------------------------------

📈 Use Cases

This tool can be applied to:

-   Production line balancing
-   Bottleneck identification
-   Capacity planning
-   WIP policy testing
-   Blocking/loss impact analysis
-   Service system education
-   Queueing theory teaching

------------------------------------------------------------------------

📄 License

This project builds upon open-source academic queueing implementations.
Please respect the original repository license when redistributing.
