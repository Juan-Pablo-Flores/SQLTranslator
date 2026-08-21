import json

import ollama
from StructuredOutput import SQLTranslatorResponse, ResponseHistory, ResponseHistoryItem
from Database.Database import Database

class SQLTranslator:
    def __init__(self) -> None:
        self.database = Database()
        self.feedback_limit = 5
        self._messages = [
            {
                "role": "system",
                "content": "Here is the database schema to use for the query.\n" +
                "### DATABASE SCHEMA ###\n" +
                self.database.schema_sql + "\n" +
                "### END DATABASE SCHEMA ###"
            },
        ]

    def translate_sql(self, user_query: str, response_history: ResponseHistory = ResponseHistory(responses=[])) -> str:

        # Check feedback_limit. Return if limit reached.
        if len(response_history.responses) >= self.feedback_limit:
            return ("Attempted translation three times but failed. Could not translate your request.\n"
                + "Attempts history:" + "\n\n" + json.dumps(json.loads(response_history.model_dump_json()), indent=4)
                + "\n\n" + json.dumps(self._messages, indent=4)
                    )

        # Add messages for current iteration
        if len(response_history.responses) > 0:
            self._messages.append({
                "role": "assistant",
                "Content": response_history.responses[-1].sql_translation.model_dump_json()
            })
            self._messages.append({
                "role": "user",
                "content": "Please correct the following error in the previous query: " + response_history.responses[-1].response_validation.error
            })
        else:
            self._messages.append(
                {
                    "role": "user",
                    "content": f"Query: {user_query}"
                }
            )

        # Ollama API call
        response = ollama.chat(
            model="sql-translator:latest",
            messages=self._messages,
            format=SQLTranslatorResponse.model_json_schema())
        sql_translator_response = SQLTranslatorResponse.model_validate_json(response.message.content)
        
        # run the SQL query and get the result
        response_validation = self.database.test_query(sql_translator_response.sql_query)
        translation_history_item = ResponseHistoryItem(
            sql_translation=sql_translator_response,
            response_validation=response_validation
        )
        response_history.responses.append(translation_history_item)

        if not response_validation.is_valid_query:
            return self.translate_sql(user_query, response_history)

        return sql_translator_response.sql_query

def main():
    try:
        user_query = input("Enter your database request.\n-> ")
        print(f"Translating your request into an SQL query...\n")
        result = SQLTranslator().translate_sql(user_query)
        print(f"SQL Query: {result}")
    except Exception as e:
        print(f"Error translating your request: {e}")   

if __name__ == "__main__":
    main()