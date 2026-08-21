from pydantic import BaseModel, Field

class SQLTranslatorResponse(BaseModel):
    sql_query: str = Field(description="The translated SQL query")

class ResponseValidation(BaseModel):
    is_valid_query: bool = Field(description="True if the sql query is valid, false otherwise.")
    error: str = Field(description="The error message obtained by running the SQL quer", default="")

class ResponseHistoryItem(BaseModel):
    sql_translation: SQLTranslatorResponse = Field(description="The SQL translator response")
    response_validation: ResponseValidation = Field(description="The response validation")
    
class ResponseHistory(BaseModel):
    responses: list[ResponseHistoryItem] = Field(description="The list of responses")

