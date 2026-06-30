import os
import json

import pyodbc
from dotenv import load_dotenv

from DBOperator import ConnectDB
import SQL_Queries


class DBManager:
    def __init__(self, conn_obj):
        self.conn = conn_obj
        self.cursor = self.conn.cursor()

    @staticmethod
    def get_data_from_json(filename):
        with open(filename, 'r', encoding='utf-8') as fp:
            python_data = json.load(fp)
        return python_data

    def insert_one(self, table_name, **data):
        columns = ', '.join(data.keys())
        SQL_QUERY = f'INSERT INTO {table_name} ({columns}) VALUES {tuple(data.values())}'
        # print(SQL_QUERY)
        return self.execute_query_cursor(SQL_QUERY)

    def insert_all(self, filename, table_name):
        data_to_insert = DBManager.get_data_from_json(filename)
        for data in data_to_insert:
            try:
                self.insert_one(table_name, **data)
                continue
            except pyodbc.Error as ex:
                print(ex)
                continue
        else:
            print(f'Данные помещены в таблицу')

    def select(self, table_name, **conditions):
        try:
            query = f'SELECT * FROM {table_name}'
            if conditions:
                query += ' WHERE ' + ' AND '.join([f'{col} = ?' for col in conditions.keys()])
                # print(query)
                results = self.cursor.execute(query, tuple(conditions.values()))
            else:
                results = self.cursor.execute(query)
        except pyodbc.Error as ex:
            print(ex)
            return None
        else:
            return results.fetchall()

    def update(self, table_name, set_data, **conditions):
        try:
            set_clause = ', '.join([f'{col} = ?' for col in set_data.keys()])
            query = f'UPDATE {table_name} SET {set_clause}'
            if conditions:
                query += ' WHERE ' + ' AND '.join([f'{col} = ?' for col in conditions.keys()])
                self.cursor.execute(query, tuple(list(set_data.values()) + list(conditions.values())))
            else:
                self.cursor.execute(query, tuple(set_data.values()))
        except pyodbc.Error as ex:
            print(ex)
        else:
            print(f'Запрос успешно выполнен')

    def delete(self, table_name, **conditions):
        try:
            query = f'DELETE FROM {table_name}'
            if conditions:
                query += ' WHERE ' + ' AND '.join([f'{col} = ?' for col in conditions.keys()])
                self.cursor.execute(query, tuple(conditions.values()))
            else:
                self.cursor.execute(query)
        except pyodbc.Error as ex:
            print(ex)
        else:
            print(f'Запрос успешно выполнен')

    def execute_query_cursor(self, SQL_QUERY):
        try:
            self.cursor.execute(SQL_QUERY)
        except pyodbc.Error as ex:
            print(ex)
            return False
        else:
            return True

    # def fill_table(self, database_name, table_name, filename, sql_query):
    #     self.cursor.execute(f'USE {database_name}')
    #     data_to_fill_list = DBManager.get_data_from_json(filename)
    #     for data in data_to_fill_list:
    #         try:
    #             self.cursor.execute(sql_query(table_name, data))
    #         except pyodbc.Error as ex:
    #             print(ex)
    #             continue
    #         else:
    #             print(f'Данные помещены в таблицу')


if __name__ == '__main__':
    load_dotenv()
    DRIVER = os.getenv('MS_SQL_DRIVER')
    SERVER = os.getenv('MS_SQL_SERVER')
    DATABASE = 'EmployersVacancies513'
    PAD_DATABASE = os.getenv('MS_SQL_PAD_DATABASE')
    USER = os.getenv('MS_SQL_USER')
    PASSWORD = os.getenv('MS_SQL_KEY')

    manager_conn = ConnectDB.connect_to_db(DRIVER, SERVER, DATABASE, USER, PASSWORD)
    db_manager = DBManager(manager_conn)
    # db_manager.fill_table(DATABASE, 'Employers', r'data\employers.json', SQL_Queries.fill_employers)
    # db_manager.fill_table(DATABASE, 'Vacancies', r'data\vacancies.json', SQL_Queries.fill_vacancies)
    db_manager.insert_all(r'data\employers.json', 'Employers')
    db_manager.insert_all(r'data\vacancies.json', 'Vacancies')
    print(db_manager.select('Vacancies', salary_from=120000, city='Крекшино (Московская область)'))
    db_manager.update('Vacancies', {'salary_to': 120000}, salary_from=120000, city='Крекшино (Московская область)')
    print(db_manager.select('Vacancies', salary_from=120000, city='Крекшино (Московская область)'))
    db_manager.delete('Vacancies', salary_from=120000, city='Крекшино (Московская область)')
    print(db_manager.select('Vacancies', salary_from=120000, city='Крекшино (Московская область)'))
