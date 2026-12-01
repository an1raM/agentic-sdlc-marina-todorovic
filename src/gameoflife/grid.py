class Grid:
    def __init__(self, cells):
        self._cells = cells
        self.rows = len(cells)
        self.columns = len(cells[0])

    def is_alive(self, row, column):
        return self._cells[row][column]
