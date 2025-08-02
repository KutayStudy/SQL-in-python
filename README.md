# SQL-in-python
This project implements a basic SQL-like interpreter in Python that reads commands from a .txt file and performs in-memory database operations with advanced exception system. It supports fundamental SQL functionalities such as table creation, data insertion, selection, update, deletion, counting, and table joining — all simulated using Python dictionaries.

Supported Commands

CREATE_TABLE [table_name] [col1,col2,...]: Creates a new table with the specified columns.

INSERT [table_name] [val1,val2,...]: Inserts a new row into the given table.

SELECT [table_name] [col1,col2,...|*] WHERE {condition}: Selects rows from the table matching the given condition.

UPDATE [table_name] {new_values} WHERE {condition}: Updates rows matching the condition.

DELETE [table_name] [WHERE {condition}]: Deletes rows matching the condition, or all rows if no condition is given.

COUNT [table_name] WHERE {*|{condition}}: Counts the number of rows that meet the condition.

JOIN [table1,table2] ON [column_name]: Performs an inner join between two tables on the given column.


<img width="587" height="590" alt="m1" src="https://github.com/user-attachments/assets/59a31465-f69d-4862-9e5a-68b381630e27" />

<img width="483" height="329" alt="m2" src="https://github.com/user-attachments/assets/e9075fa5-97f6-4edc-a0b0-87b151fd04a0" />

<img width="588" height="638" alt="update1" src="https://github.com/user-attachments/assets/6b3c7cf8-fc81-459b-869f-fb5b1f91721c" />

<img width="672" height="350" alt="jpin" src="https://github.com/user-attachments/assets/78060115-a4b9-4405-9035-9cd69545989b" />
