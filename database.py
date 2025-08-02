from sys import argv
import json
import re
import locale

locale.setlocale(locale.LC_ALL, "en_US")

def print_table(table_name,database):
    """Take columns and rows from the given database and then prints the table with the table name in formatted string"""
    our_table = database[table_name]
    columns = our_table["columns"]
    rows = our_table["rows"]
    #This loop for determine the max length in every column
    column_length = []
    #Get the column and rows with a specific index.
    for (index, column) in enumerate(columns):
        column_list = [column]
        for index2 in range(0, len(rows)):
            column_list.append(rows[index2][index])
        #Find the longest and assign it to column_length
        max_length = 0
        for element in column_list:
            if len(element) > max_length:
                max_length = len(element)
        column_length.append(max_length)
    print("Table: {}".format(table_name)) #Prints the name of the table at the beginning of the table
    print("+" + "+".join(["-" * (length + 2) for length in column_length]) + "+") #Create the top border of the table according to the column lengths dynamically.
    #Put a pipe at the beginning, then put the column name with arranged length and put a pipe again, do it until column names finished then print it
    starting_column = "| "
    for (j, column_name) in enumerate(columns):
        formatted_title = "{:<{length}}".format(column_name, length=column_length[j])
        if j == (len(columns) - 1):
            starting_column += formatted_title + " |"
        else:
            starting_column += formatted_title + " | "
    print(starting_column)
    print("+" + "+".join(["-" * (length + 2) for length in column_length]) + "+") #Create the border between columns and rows according to the column lengths dynamically.
    #Put a pipe at the beginning, then put the row name with arranged length and put a pipe again, do it until all rows finished then print it
    for row_list in rows:
        starting_row = "| "
        for (j2, row_name) in enumerate(row_list):
            formatted_row = "{:<{length}}".format(row_name, length=column_length[j2])
            if j2 == (len(row_list) - 1):
                starting_row+= formatted_row + " |"
            else:
                starting_row += formatted_row + " | "
        print(starting_row, end="\n")
    print("+" + "+".join(["-"*(length + 2) for length in column_length]) + "+")#Create the bottom border of the table according to the column lengths dynamically.
    print("#######################################################\n")

def create_table(command,database):
    """Get the command and create a dictionary in the database with table_name , columns and rows.Then print the information about creating process"""
    try:
        pattern = r"^CREATE_TABLE\s\w+\s[\w,]+$" #Define pattern for take the correct input
        matching_situation = re.match(pattern, command) #Control the input
        if matching_situation:
            table_name = command.split()[1]
            columns_list = command.split()[2:]
            columns = columns_list[0].split(",")
            database[table_name] = {"columns":columns,"rows":[]}
            print("###################### CREATE #########################")
            print("Table \'{}\' created with columns: {}".format(table_name,columns))#Print the information about creating process
            print("#######################################################\n")
        else:
            raise SyntaxError

    except SyntaxError:
        print("####################### SYNTAX ERROR ##########################")
        print("Command ({}) doesn't match with sql syntax".format(str(command)[0:-1]))
        print("###############################################################\n")


def insert(command,database):
    """Pull the datas in command and insert to the database.Then, print the information about insert process and new version of table"""
    try:
        pattern = r"^INSERT\s\w+\s[\w\s,]+$" #Define pattern for take the correct input
        matching_situation = re.match(pattern, command) #Control the input
        if matching_situation:
            clean_command = command.strip().split(" ",2) #split to 3 pieces(this is important to pull data)
            table_name = clean_command[1]
            datas = clean_command[2]
            database[table_name]["rows"].append(list(datas.split(",")))
            print("###################### INSERT #########################")
            print("Inserted into \'{}\': {}\n".format(table_name,tuple(datas.split(",")))) #Print the information about inserting process
            print_table(table_name,database)
        else:
            raise SyntaxError

    except KeyError:
        #if table name doesn't exist
        clean_command = command.strip().split(" ", 2)
        table_name = clean_command[1]
        datas = clean_command[2]
        print("###################### INSERT #########################")
        print("Table {} not found".format(table_name))
        print("Inserted into \'{}\': {}".format(table_name,tuple(datas.split(","))))
        print("#######################################################\n")

    except SyntaxError:
        print("####################### SYNTAX ERROR ##########################")
        print("Command ({}) doesn't match with sql syntax".format(str(command)[0:-1]))
        print("###############################################################\n")

def delete(command,database):
    """Pull the datas in command and delete from the database.Then, print the information about deleting process and new version of table"""
    try:
        pattern1= r"^DELETE\s(\w+)\sWHERE\s({.*})$"#Define pattern for take the correct input
        pattern2= r"^DELETE\s\w+$"
        matching_situation1 = re.match(pattern1, command) #Control the input
        matching_situation2 = re.match(pattern2, command) #Control the special case(deleting all rows in table)
        if matching_situation1:
            table_name = command.split()[1]
            our_table = database[table_name]
            datas = command.split("WHERE")[1]
            datas_dictionary = json.loads(datas) #take the string and convert to dictionary
            deleting_data = []
            #Finds which index is the given condition in columns. And checks if it matches the relevant index of all rows, then append the matching rows to the list
            for key,value in datas_dictionary.items():
                index = our_table["columns"].index(key)
                for rows_length in range(len(our_table["rows"])):
                    if our_table["rows"][rows_length][index] == str(value):
                        deleting_data.append(our_table["rows"][rows_length])
            #Deletes the chosen rows
            for data_list in deleting_data:
                our_table["rows"].remove(data_list)
            print("###################### DELETE #########################")
            print("Deleted from \'{}\' where {}".format(table_name,datas_dictionary)) #Print the information about deleting process
            print("{} rows deleted.\n".format(len(deleting_data)))
            print_table(table_name, database)
        elif matching_situation2:
            #this match is special case(If no condition is provided, all rows will be deleted)
            table_name = command.split()[1]
            our_table = database[table_name]
            if len(our_table["rows"]) == 0:
                print("###################### DELETE #########################")
                print("The \'{}\' table is already empty.There are no rows to delete\n".format(table_name))
            else:
                our_table["rows"] = []  # clear the rows
                print("###################### DELETE #########################")
                print("All rows from the \'{}\' table have been deleted.\n".format(table_name))
            print_table(table_name,database)
        else:
            raise SyntaxError

    except KeyError:
        #if table name doesn't exist
        table_name = command.split()[1]
        if len(command.split()) == 2:
            print("###################### DELETE #########################")
            print("Deleted all rows from \'{}\'".format(table_name))
            print("Table {} not found".format(table_name))
            print("0 rows deleted.")
            print("#######################################################\n")
        else:
            datas = command.split("WHERE")[1]
            datas_dictionary = json.loads(datas) #take the string and convert to dictionary
            print("###################### DELETE #########################")
            print("Deleted from \'{}\' where {}".format(table_name,datas_dictionary))
            print("Table {} not found".format(table_name))
            print("0 rows deleted.")
            print("#######################################################\n")
    except ValueError:
        #if condition name does not exist
        table_name = command.split()[1]
        datas = command.split("WHERE")[1]
        datas_dictionary = json.loads(datas) #take the string and convert to dictionary
        #this operation prints the error as soon as it finds the first problem.(if there is one problem,this will be error so we don't have to look next)
        doesnt_exist_list = []
        if len(doesnt_exist_list) < 1:
            for element in datas_dictionary.keys():
                if element in database[table_name]["columns"]:
                    continue
                else:
                    doesnt_exist_list.append(element)
                    break
        print("###################### DELETE #########################")
        print("Deleted from \'{}\' where {}".format(table_name,datas_dictionary))
        print("Column {} does not exist".format(doesnt_exist_list[0]))
        print("0 rows deleted.\n")
        print_table(table_name,database)
    except SyntaxError:
        print("####################### SYNTAX ERROR ##########################")
        print("Command ({}) doesn't match with sql syntax".format(str(command)[0:-1]))
        print("###############################################################\n")

def select(command,database):
    """Pull the datas in command and select the required conditions and pull from the database.Then, print the condition and information about select process"""
    try:
        pattern = r"^SELECT\s\w+\s[\w, *]+\sWHERE\s{.*}$"#Define pattern for take the correct input
        matching_situation = re.match(pattern,command)#Control the input
        if matching_situation:
            split_to_command = command.split()
            table_name = split_to_command[1]
            our_table = database[table_name]
            #Select the all columns is special case so we handle it in if block
            if split_to_command[2] == "*":
                required_columns = our_table["columns"]
            else:
                required_columns = split_to_command[2].split(",")
            selecting_parameter = command.split("WHERE")[1]
            condition_dictionary = json.loads(selecting_parameter) #Take the string and convert to dictionary
            index_value_dictionary = {}
            for key,value in condition_dictionary.items():
                index_value_dictionary[our_table["columns"].index(key)] = value
            #Bring all rows in order .If all conditions match with one row, add this row's data to the list and repeat until check all rows
            selected_students_all_data = []
            for length in range(len(our_table["rows"])):
                match_counter = 0
                for index,value in index_value_dictionary.items():
                    if our_table["rows"][length][index] == str(value):
                        match_counter += 1
                if match_counter == len(condition_dictionary.items()):
                    selected_students_all_data.append((our_table["rows"][length]))
            #Put only the requested data of the matching rows into a list
            selected_students_required_data = []
            for length in range(len(selected_students_all_data)):
                for my_string in required_columns:
                    index2 = our_table["columns"].index(my_string)
                    selected_students_required_data.append(selected_students_all_data[length][index2])
            print("###################### SELECT #########################")
            print("Condition: {}".format(condition_dictionary))
            #to have the required data in brackets and all in square brackets when printing
            selected_students_required_data_in_list= []
            for index3 in range(0,len(selected_students_required_data),len(required_columns)):
                selected_students_required_data_in_list.append(tuple(selected_students_required_data[index3:index3+len(required_columns)]))
            print("Select result from \'{}\': {}".format(table_name,selected_students_required_data_in_list))
            print("#######################################################\n")
        else:
            raise SyntaxError

    except KeyError:
        #if table name doesn't exist
        split_to_command = command.split()
        table_name = split_to_command[1]
        selecting_parameter = command.split("WHERE")[1]
        condition_dictionary = json.loads(selecting_parameter) #take the string and convert to dictionary
        print("###################### SELECT #########################")
        print("Table {} not found".format(table_name))
        print("Condition: {}".format(condition_dictionary))
        print("Select result from \'{}\': None".format(table_name))
        print("#######################################################\n")

    except ValueError:
        #if condition name does not exist
        split_to_command = command.split()
        table_name = split_to_command[1]
        required_columns = split_to_command[2].split(",")
        selecting_parameter = command.split("WHERE")[1]
        condition_dictionary = json.loads(selecting_parameter) # take the string and convert to dictionary
        #This operation prints the error as soon as it finds the first problem.(if there is one problem,this will be error so we don't have to look next)
        doesnt_exist_list = []
        if len(doesnt_exist_list) < 1:
            for element in required_columns: #Firstly, looks the required_columns to find out if columns exist or not
                if element in database[table_name]["columns"]:
                    continue
                else:
                    doesnt_exist_list.append(element)
                    break
        if len(doesnt_exist_list) < 1:
            for element in condition_dictionary.keys(): # Then, looks the condition_dictionary's keys to find out if columns exist or not
                if element in database[table_name]["columns"]:
                    continue
                else:
                    doesnt_exist_list.append(element)
                    break
        print("###################### SELECT #########################")
        print("Column {} does not exist".format(doesnt_exist_list[0]))
        print("Condition: {}".format(condition_dictionary))
        print("Select result from \'{}\': None".format(table_name))
        print("#######################################################\n")

    except SyntaxError:
        print("####################### SYNTAX ERROR ##########################")
        print("Command ({}) doesn't match with sql syntax".format(str(command)[0:-1]))
        print("###############################################################\n")


def update(command,database):
    """Pull the datas in command and select the required conditions and pull the row which has this conditions from the database and modify this row.Then, print the information about update process and updated table"""
    try:
        pattern = r"^UPDATE\s\w+\s{.*}\sWHERE\s{.*}$"#Define pattern for take the correct input
        matching_situation = re.match(pattern, command)#Control the input
        if matching_situation:
            table_name = command.split()[1]
            our_table = database[table_name]
            changing_parameter = command.split("WHERE")[0].split()[2:]
            selecting_parameter = command.split("WHERE")[1]
            #Take the string and convert to dictionary 2 times
            selecting_data_dictionary = json.loads(selecting_parameter)
            changing_data = ''
            for item in changing_parameter:
                changing_data += item + " "
            changing_data_dictionary = json.loads(changing_data)
            #Find the index of what is changing and what is selecting.Then,bring all rows' selecting part if it is matches , change the changing part with the given changing_data
            for key,value in changing_data_dictionary.items():
                index = our_table["columns"].index(key)
                for key2,value2 in selecting_data_dictionary.items():
                    index2 = our_table["columns"].index(key2)
                    for length in range(len(our_table["rows"])):
                        if our_table["rows"][length][index2] == str(value2):
                            our_table["rows"][length][index] = str(value)
            print("###################### UPDATE #########################")
            print("Updated \'{}\' with {} where {}".format(table_name,changing_data_dictionary,selecting_data_dictionary))
            print("{} rows updated.\n".format(len(changing_data_dictionary.values())))
            print_table(table_name,database)
        else:
            raise SyntaxError

    except KeyError:
        #if table name doesn't exist
        table_name = command.split()[1]
        changing_parameter = command.split("WHERE")[0].split()[2:]
        selecting_parameter = command.split("WHERE")[1]
        #Take the string and convert to dictionary 2 times
        selecting_data_dictionary = json.loads(selecting_parameter)
        changing_data = ''
        for item in changing_parameter:
            changing_data += item + " "
        changing_data_dictionary = json.loads(changing_data)
        print("###################### UPDATE #########################")
        print("Updated \'{}\' with {} where {}".format(table_name, changing_data_dictionary,selecting_data_dictionary))
        print("Table {} not found".format(table_name))
        print("0 rows updated.")
        print("#######################################################\n")

    except ValueError:
        #if condition name does not exist
        table_name = command.split()[1]
        changing_parameter = command.split("WHERE")[0].split()[2:]
        selecting_parameter = command.split("WHERE")[1]
        #Take the string and convert to dictionary 2 times
        selecting_data_dictionary = json.loads(selecting_parameter)
        changing_data = ''
        for item in changing_parameter:
            changing_data += item + " "
        changing_data_dictionary = json.loads(changing_data)
        doesnt_exist_list = []
        #This operation prints the error as soon as it finds the first problem.(if there is one problem,this will be error so we don't have to look next)
        if len(doesnt_exist_list) < 1:
            for element in changing_data_dictionary.keys():
                if element in database[table_name]["columns"]:
                    continue
                else:
                    doesnt_exist_list.append(element)
                    break
        if len(doesnt_exist_list) < 1:
            for element in selecting_data_dictionary.keys():
                if element in database[table_name]["columns"]:
                    continue
                else:
                    doesnt_exist_list.append(element)
                    break
        print("###################### UPDATE #########################")
        print("Updated \'{}\' with {} where {}".format(table_name, changing_data_dictionary,selecting_data_dictionary))
        print("Column {} does not exist".format(doesnt_exist_list[0]))
        print("0 rows updated.\n")
        print_table(table_name,database)

    except SyntaxError:
        print("####################### SYNTAX ERROR ##########################")
        print("Command ({}) doesn't match with sql syntax".format(str(command)[0:-1]))
        print("###############################################################\n")


def count(command,database):
    """Pull the datas in command and look to database to find how many rows satisfying a given condition.Then print the number of rows which is satisfying a given condition and information about count process"""
    try:
        pattern = r"^COUNT\s\w+\sWHERE\s(\*|{.*})$"#Define pattern for take the correct input
        matching_situation = re.match(pattern, command)#Control the input
        if matching_situation:
            table_name = command.split()[1]
            our_table = database[table_name]
            #if no condition is specified,count all the rows.
            if command.split("WHERE")[1].strip() == "*":
                print("###################### COUNT #########################")
                print("Count: {}".format(len(our_table["rows"])))
                print("Total number of entries in \'{}\' is {}".format(table_name,len(our_table["rows"])))
                print("#######################################################\n")
            else:
                counting_data = command.split("WHERE")[1]
                counting_data_dictionary = json.loads(counting_data) #take string and convert to dictionary
                counter = 0
                index_list = []
                value_list = []
                for key,value in counting_data_dictionary.items():
                    index_list.append(our_table["columns"].index(key)) #find the key's index and append to list
                    value_list.append(value) # take the value and append the list
                #check whether the value of all rows in the desired indexs is equal to the given values.If it is counter increases by one
                for length in range(len(our_table["rows"])):
                    matching_counter = 0
                    for index in index_list:
                        for value in value_list:
                            if our_table["rows"][length][index] == str(value):
                                matching_counter += 1
                        if matching_counter == len(counting_data_dictionary.items()):
                            counter += 1
                print("###################### COUNT #########################")
                print("Count: {}".format(counter))
                print("Total number of entries in \'{}\' is {}".format(table_name,counter))
                print("#######################################################\n")
        else:
            raise SyntaxError

    except KeyError:
        #if table name doesn't exist
        table_name = command.split()[1]
        print("###################### COUNT #########################")
        print("Table {} not found".format(table_name))
        print("Total number of entries in \'{}\' is 0".format(table_name))
        print("#######################################################\n")
    except ValueError:
        #if condition name does not exist
        table_name = command.split()[1]
        counting_data = command.split("WHERE")[1]
        counting_data_dictionary = json.loads(counting_data)#take string to convert dictionary
        doesnt_exist_list = []
        # This operation prints the error as soon as it finds the first problem.(if there is one problem,this will be error so we don't have to look next)
        if len(doesnt_exist_list) < 1:
            for element in counting_data_dictionary.keys():
                if element in database[table_name]["columns"]:
                    continue
                else:
                    doesnt_exist_list.append(element)
                    break
        print("###################### COUNT #########################")
        print("Column {} does not exist".format(doesnt_exist_list[0]))
        print("Total number of entries in \'{}\' is 0".format(table_name))
        print("#######################################################\n")
    except SyntaxError:
        print("####################### SYNTAX ERROR ##########################")
        print("Command ({}) doesn't match with sql syntax".format(str(command)[0:-1]))
        print("###############################################################\n")

def join(command,database):
    """Pull the two tables names and selected column from the command,then pull the all columns and rows in these two tables from database and merge it
    according to selected column in temporary database.Finally print the information about join process and merged table """
    try:
        pattern = r"^JOIN\s\w+,\w+\sON\s\w+$" #Define pattern for take the correct input
        matching_situation = re.match(pattern, command) #Control the input
        if matching_situation:
            table_names = command.split()[1].split(",")
            merged_data = command.split("ON")[1].strip()
            temporary_database = {"Joined Table":{"columns":[],"rows":[]}} #create a temporary database to merge all datas from two tables
            #collect the all columns from two tables to a temporary database's columns list
            for table_name in table_names:
                for elements in database[table_name]["columns"]:
                    temporary_database["Joined Table"]["columns"].append(elements)
            index = database[table_names[0]]["columns"].index(merged_data) # Find the selected data index in table 1
            index2 = database[table_names[1]]["columns"].index(merged_data) # Find the selected data index in table 2
            #If two rows' selected data matches, append this two row side by side to the temporary database's rows list
            for first_row in database[table_names[0]]["rows"]:
                for second_row in database[table_names[1]]["rows"]:
                    if first_row[index] == second_row[index2]:
                        temporary_database["Joined Table"]["rows"].append(first_row + second_row)
            print("####################### JOIN ##########################")
            print("Join tables {} and {}".format(table_names[0],table_names[1]))
            print("Join result ({} rows):\n".format(len(temporary_database["Joined Table"]["rows"])))
            print_table("Joined Table",temporary_database)
        else:
            raise SyntaxError

    except KeyError:
        #if table name doesn't exist
        table_names = command.split()[1].split(",")
        doesnt_exist_list = []
        #This operation prints the error as soon as it finds the first problem.(if there is one problem,this will be error so we don't have to look next)
        if len(doesnt_exist_list) < 1:
            for table_name in table_names:
                if table_name in database.keys():
                    continue
                else:
                    doesnt_exist_list.append(table_name)
                    break
        print("####################### JOIN ##########################")
        print("Join tables {} and {}".format(table_names[0],table_names[1]))
        print("Table {} does not exist".format(doesnt_exist_list[0]))
        print("#######################################################\n")

    except ValueError:
        #if condition name does not exist
        table_names = command.split()[1].split(",")
        merged_data = command.split("ON")[1].strip()
        print("####################### JOIN ##########################")
        print("Join tables {} and {}".format(table_names[0],table_names[1]))
        print("Column {} does not exist".format(merged_data))
        print("#######################################################\n")

    except SyntaxError:
        print("####################### SYNTAX ERROR ##########################")
        print("Command ({}) doesn't match with sql syntax".format(str(command)[0:-1]))
        print("###############################################################\n")

def basic_control_of_syntax(line):
    """Checks if it starts with valid commands"""
    try:
        command_list = ["CREATE_TABLE","INSERT","DELETE","SELECT","UPDATE","COUNT","JOIN",""]
        assert line.split()[0] in command_list
    except AssertionError:
        print("####################### SYNTAX ERROR ##########################")
        print("Command ({}) doesn't match with sql syntax".format(str(line)[0:-1]))
        print("###############################################################\n")


def command_analysis(database):
    """Reads the entered text file and analyzes each line one by one and takes the necessary action."""
    with open(argv[1], "r") as f_in:
        lines = f_in.readlines()
    for line in lines:
        if line.strip() == "":
            continue
        basic_control_of_syntax(line)
        if line.split()[0] == "CREATE_TABLE":
            create_table(line,database)
        elif line.split()[0] == "INSERT":
            insert(line,database)
        elif line.split()[0] == "SELECT":
            select(line,database)
        elif line.split()[0] == "UPDATE":
            update(line,database)
        elif line.split()[0] == "DELETE":
            delete(line,database)
        elif line.split()[0] == "COUNT":
            count(line,database)
        elif line.split()[0] == "JOIN":
            join(line,database)

def main():
    database = {}
    command_analysis(database)

if __name__ == "__main__":
    main()