from language.book import Book

class Describer:
    book: Book

    def __init__(self, book):
        self.book = book


    def describe(self) -> str:
        return ""


    def writeln(self, text) -> None:
        self.book.writeln(text)


    def write(self, text) -> None:
        self.book.write(text)


    def newpage(self) -> None:
        self.book.newpage()
    