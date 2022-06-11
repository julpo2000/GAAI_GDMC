from gdpc.toolbox import writeBook

class Book:
    book: str = ""
    title: str = ""
    author: str = ""
    description: str = ""

    def remove_invalid_chars(self) -> None:
        self.book = self.book.replace("'", "")


    def writeln(self, text) -> None:
        text = str(text)
        text = text[0].upper() + text[1:]
        self.book += f"{text}\n"


    def write(self, text) -> None:
        text = str(text)
        text = text[0].upper() + text[1:]
        self.book += f"{text} "


    def newpage(self) -> None:
        self.book += "\f"


    def generate(self) -> str:
        self.remove_invalid_chars()
        return writeBook(self.book, self.title, self.author, self.description)

        