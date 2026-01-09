class CustomValidationError(Exception):
    def __init__(self, prompt_index: int, prompt_label: str, message: str):            
        super().__init__(message)
        self.prompt_index = prompt_index
        self.prompt_label = prompt_label
        self.message = message