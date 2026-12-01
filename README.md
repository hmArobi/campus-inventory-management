\# Campus Inventory Management System



A web-based inventory management application developed using Python and Flask for managing university and computer laboratory equipment.



\## Features



1\. Product Management — Add, view, edit, and delete products.

2\. Supplier Management — Manage supplier information.

3\. Stock-In — Record incoming stock and update quantities.

4\. Stock-Out — Record outgoing stock and prevent issuing more than the available quantity.

5\. Low-Stock Alerts — Identify products at or below their minimum stock level.



\## Technologies



\- Python 3.13

\- Flask

\- MariaDB

\- PyMySQL

\- HTML and CSS

\- pytest and pytest-cov

\- Git and GitHub

\- GitHub Actions



\## Installation



1\. Clone the repository:



&#x20;  `git clone https://github.com/hmArobi/campus-inventory-management.git`



2\. Enter the project directory:



&#x20;  `cd campus-inventory-management`



3\. Create and activate a virtual environment:



&#x20;  `python -m venv venv`



&#x20;  `.\\venv\\Scripts\\Activate.ps1`



4\. Install dependencies:



&#x20;  `pip install -r requirements.txt`



5\. Start MariaDB using XAMPP and create the database:



&#x20;  `CREATE DATABASE campus\_inventory\_db;`



6\. Create a `.env` file in the project root with your database settings:



&#x20;  ```text

&#x20;  DB\_HOST=localhost

&#x20;  DB\_PORT=3306

&#x20;  DB\_USER=root

&#x20;  DB\_PASSWORD=

&#x20;  DB\_NAME=campus\_inventory\_db

&#x20;  ```



7\. Initialize the database:



&#x20;  `python init\_db.py`



8\. Run the application:



&#x20;  `python run.py`



9\. Open `http://127.0.0.1:5000` in your browser.



\## Testing



Run automated tests:



`pytest -v`



Run coverage:



`pytest --cov=app --cov-report=term-missing`



The current automated test suite contains two tests: one for database connection configuration using a mock and one for Flask route registration.



Latest recorded result: 2 passed, with 18% overall code coverage. Product, supplier, and stock operations were also manually tested.



\## Continuous Integration



GitHub Actions runs the pytest suite on pushes and pull requests targeting the main branch.



\## Database Tables



\- `products`

\- `suppliers`

\- `stock\_transactions`



\## Project Status



The five core inventory modules are implemented. Automated test coverage and additional design improvements remain areas for future development.



\## Author



Developed as a Software Engineering Sessional project.

