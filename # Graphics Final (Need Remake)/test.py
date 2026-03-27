import tkinter as tk


class PointEditorWithLoading:
    def __init__(self, root):
        self.root = root
        self.root.title("Point Editor with Loading")

        # Create canvas
        self.canvas = tk.Canvas(root, width=400, height=400, bg="white")
        self.canvas.pack()

        # Bind mouse events
        self.canvas.bind("<B1-Motion>", self.drag_point)
        self.canvas.bind("<ButtonRelease-1>", self.release_point)
        self.canvas.bind("<Button-3>", self.show_popup_menu)

        # Initialize points
        self.points = []
        self.selected_point = None
        self.dragged_point = None

        # Load points from file
        self.load_points_from_file()

        # Create Save button
        save_button = tk.Button(root, text="Save Points", command=self.save_points)
        save_button.pack()

        # Create popup menu
        self.popup_menu = tk.Menu(root, tearoff=0)
        self.popup_menu.add_command(label="Move Point", command=self.move_point)
        self.popup_menu.add_command(label="Delete Point", command=self.delete_point)

    def load_points_from_file(self):
        try:
            with open("points_editor.txt", "r") as file:
                for line in file:
                    x, y = map(int, line.strip().split(','))
                    new_point = self.draw_point(x, y)
                    self.points.append((new_point, x, y))
        except FileNotFoundError:
            pass  # No file found, start with an empty list

    def draw_point(self, x, y):
        return self.canvas.create_oval(x - 5, y - 5, x + 5, y + 5, fill="blue", tags="point")

    def drag_point(self, event):
        x, y = event.x, event.y
        if self.dragged_point:
            self.canvas.coords(self.dragged_point[0], x - 5, y - 5, x + 5, y + 5)

    def draw_line(self, x1, y1, x2, y2):
        return self.canvas.create_line(x1, y1, x2, y2, fill="black", width=2, tags="line")

    def release_point(self, event):
        x, y = event.x, event.y
        if not self.dragged_point:
            new_point = self.draw_point(x, y)
            self.points.append((new_point, x, y))
        else:
            # Update the coordinates of the dragged point
            index = self.points.index(self.dragged_point)
            self.points[index] = (self.dragged_point[0], x, y)

        self.dragged_point = None

    def show_popup_menu(self, event):
        # Reset selection
        self.selected_point = None

        # Find the point that was clicked
        items = self.canvas.find_overlapping(event.x, event.y, event.x, event.y)
        if items:
            self.selected_point = items[0]
            self.popup_menu.post(event.x_root, event.y_root)

    def move_point(self):
        if self.selected_point:
            self.dragged_point = (self.selected_point, *self.canvas.coords(self.selected_point))

    def delete_point(self):
        if self.selected_point:
            self.canvas.delete(self.selected_point)
            self.points = [p for p in self.points if p[0] != self.selected_point]

    def save_points(self):
        with open("points_editor.txt", "w") as file:
            for _, x, y in self.points:
                file.write(f"{x},{y}\n")


if __name__ == "__main__":
    root = tk.Tk()
    app = PointEditorWithLoading(root)
    root.mainloop()
