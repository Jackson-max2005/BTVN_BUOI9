import tkinter as tk
from tkinter import messagebox
import time


class Node:
    def __init__(self, state, parent=None, action=None, depth=0, heuristic=0):
        self.state = state
        self.parent = parent
        self.action = action
        self.depth = depth
        self.heuristic = heuristic 


def find_zero(state):
    for i in range(3):
        for j in range(3):
            if state[i][j] == 0:
                return i, j


def state_to_tuple(state):
    return tuple(tuple(row) for row in state)


def calculate_manhattan(state, goal_state):
    distance = 0
    goal_pos = {}
    for i in range(3):
        for j in range(3):
            goal_pos[goal_state[i][j]] = (i, j)

    for i in range(3):
        for j in range(3):
            val = state[i][j]
            if val != 0:
                goal_i, goal_j = goal_pos[val]
                distance += abs(i - goal_i) + abs(j - goal_j)
    return distance


def generate_children(node, goal_state):
    children = []
    x, y = find_zero(node.state)
    moves = [
        (-1, 0, "UP"),
        (1, 0, "DOWN"),
        (0, -1, "LEFT"),
        (0, 1, "RIGHT")
    ]
    for dx, dy, action in moves:
        nx, ny = x + dx, y + dy
        if 0 <= nx < 3 and 0 <= ny < 3:
            new_state = [row[:] for row in node.state]
            new_state[x][y], new_state[nx][ny] = new_state[nx][ny], new_state[x][y]
            h_val = calculate_manhattan(new_state, goal_state)
            
            child = Node(
                state=new_state,
                parent=node,
                action=action,
                depth=node.depth + 1,
                heuristic=h_val
            )
            children.append(child)
    return children


def get_solution(goal_node):
    path = []
    current = goal_node
    while current is not None:
        path.append(current)
        current = current.parent
    path.reverse()
    return path


def hill_climbing_generator(initial_state, goal_state):
    h_start = calculate_manhattan(initial_state, goal_state)
    current_node = Node(initial_state, heuristic=h_start)
    visited = set()
    visited.add(state_to_tuple(initial_state))

    while True:
        yield current_node, False, None

        if current_node.state == goal_state:
            yield current_node, True, get_solution(current_node)
            return
        children = generate_children(current_node, goal_state)
        if not children:
            break
        valid_children = [c for c in children if state_to_tuple(c.state) not in visited]
        
        if not valid_children:
            break
            
        valid_children.sort(key=lambda node: node.heuristic)
        best_child = valid_children[0]
        if best_child.heuristic <= current_node.heuristic:
            current_node = best_child
            visited.add(state_to_tuple(current_node.state))
        else:
            break

    yield current_node, False, None


class PuzzleApp:
    def __init__(self, root):
        self.root = root
        self.root.title("8-Puzzle Hill Climbing ")
        self.root.geometry("850x650")
        self.root.configure(bg="#f0f2f5")

        self.TILE_SIZE = 80
        self.GAP = 5
        self.tiles = {} 
        self.current_display_state = None
        self.is_running = False

        self.step_generator = None
        self.nodes_explored = 0
        self.start_time = 0

        self.create_widgets()
        self.set_default_values()

    def create_widgets(self):
        title_lbl = tk.Label(self.root, text="8-PUZZLE HILL CLIMBING", font=("Helvetica", 18, "bold"), bg="#f0f2f5", fg="#1e293b")
        title_lbl.pack(pady=15)
        
        input_frame = tk.Frame(self.root, bg="#f0f2f5")
        input_frame.pack(pady=10)
        
        init_box = tk.LabelFrame(input_frame, text=" Trạng thái ban đầu ", font=("Arial", 11, "bold"), bg="#f0f2f5", fg="#475569")
        init_box.grid(row=0, column=0, padx=20)
        self.initial_entries = []
        for i in range(3):
            row_entries = []
            for j in range(3):
                e = tk.Entry(init_box, width=3, font=("Arial", 16), justify="center", bd=2)
                e.grid(row=i, column=j, padx=6, pady=6)
                row_entries.append(e)
            self.initial_entries.append(row_entries)
            
        goal_box = tk.LabelFrame(input_frame, text=" Trạng thái đích ", font=("Arial", 11, "bold"), bg="#f0f2f5", fg="#475569")
        goal_box.grid(row=0, column=1, padx=20)
        self.goal_entries = []
        for i in range(3):
            row_entries = []
            for j in range(3):
                e = tk.Entry(goal_box, width=3, font=("Arial", 16), justify="center", bd=2)
                e.grid(row=i, column=j, padx=6, pady=6)
                row_entries.append(e)
            self.goal_entries.append(row_entries)

        main_layout = tk.Frame(self.root, bg="#f0f2f5")
        main_layout.pack(pady=15, fill=tk.BOTH, expand=True)
        
        canvas_container = tk.Frame(main_layout, bg="#cbd5e1", padx=4, pady=4)
        canvas_container.pack(side=tk.LEFT, padx=40)
        canvas_width_height = 3 * self.TILE_SIZE + 4 * self.GAP
        self.canvas = tk.Canvas(canvas_container, width=canvas_width_height, height=canvas_width_height, bg="#e2e8f0", highlightthickness=0)
        self.canvas.pack()
        
        right_frame = tk.Frame(main_layout, bg="#f0f2f5")
        right_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=20)
        
        self.solve_button = tk.Button(right_frame, text=" CHẠY THUẬT TOÁN ", font=("Arial", 12, "bold"), bg="#22c55e", fg="white", activebackground="#16a34a", activeforeground="white", command=self.start_solving, padx=8, pady=8)
        self.solve_button.pack(fill=tk.X, pady=5)
        
        self.status_label = tk.Label(right_frame, text="Trạng thái: Sẵn sàng", font=("Arial", 11, "italic"), bg="#f0f2f5", fg="#64748b", anchor="w")
        self.status_label.pack(fill=tk.X, pady=5)

        self.result_text = tk.Text(right_frame, width=40, height=15, font=("Consolas", 10), bd=2, relief=tk.SUNKEN)
        self.result_text.pack(fill=tk.BOTH, expand=True, pady=5)

    def set_default_values(self):
        # Trạng thái mặc định cấu hình sao cho thuật toán Hill Climbing thuần túy giải được thành công
        start_matrix = [[1, 2, 3], [0, 4, 6], [7, 5, 8]]
        goal_matrix = [[1, 2, 3], [4, 5, 6], [7, 8, 0]]
        for i in range(3):
            for j in range(3):
                self.initial_entries[i][j].insert(0, str(start_matrix[i][j]))
                self.goal_entries[i][j].insert(0, str(goal_matrix[i][j]))
        self.draw_puzzle(start_matrix)

    def read_matrix(self, entries):
        matrix = []
        for i in range(3):
            row = []
            for j in range(3):
                val = entries[i][j].get().strip()
                row.append(int(val) if val else 0)
            matrix.append(row)
        return matrix

    def draw_puzzle(self, state, tile_bg="#ffffff", text_fg="#1e293b"):
        self.canvas.delete("all")
        self.tiles = {}
        self.current_display_state = [row[:] for row in state]
        for i in range(3):
            for j in range(3):
                val = state[i][j]
                if val != 0:
                    x1 = j * self.TILE_SIZE + (j + 1) * self.GAP
                    y1 = i * self.TILE_SIZE + (i + 1) * self.GAP
                    x2 = x1 + self.TILE_SIZE
                    y2 = y1 + self.TILE_SIZE
                    self.canvas.create_rectangle(x1, y1, x2, y2, fill=tile_bg, outline="#94a3b8", width=2, tags=f"tile_{val}")
                    self.canvas.create_text((x1 + x2) / 2, (y1 + y2) / 2, text=str(val), font=("Arial", 22, "bold"), fill=text_fg, tags=f"tile_{val}")

    def start_solving(self):
        if self.is_running:
            return

        try:
            initial = self.read_matrix(self.initial_entries)
            goal = self.read_matrix(self.goal_entries)
            all_nums = sorted([num for row in initial for num in row])
            if all_nums != list(range(9)):
                raise ValueError("Ma trận nhập vào phải chứa đầy đủ các số từ 0 đến 8")
  
            self.canvas.config(bg="#e2e8f0")
            self.result_text.delete(1.0, tk.END)
            self.solve_button.config(state=tk.DISABLED)
            self.is_running = True
            self.nodes_explored = 0
            self.start_time = time.time()
            self.step_generator = hill_climbing_generator(initial, goal)
            self.process_next_step()

        except ValueError as ve:
            messagebox.showerror("Lỗi dữ liệu", str(ve))
            self.solve_button.config(state=tk.NORMAL)
            self.is_running = False

    def process_next_step(self):
        if not self.is_running:
            return

        try:
            current_node, success, solution = next(self.step_generator)
            self.nodes_explored += 1

            if current_node:
                self.draw_puzzle(current_node.state, tile_bg="#f8fafc", text_fg="#334155")
                self.status_label.config(text=f"Đang chạy Hill Climbing - Bước hiện tại: {self.nodes_explored} (Heuristic: {current_node.heuristic})")

            if success and solution:
                end_time = time.time()
                self.status_label.config(text="Hoàn thành thành công!")
                
                self.result_text.insert(tk.END, f" 🎯 TÌM THẤY LỜI GIẢI\n")
                self.result_text.insert(tk.END, f"Thời gian xử lý : {end_time - self.start_time:.4f}s\n")
                self.result_text.insert(tk.END, f"Tổng số bước di chuyển: {len(solution) - 1}\n\n")

                for step, node in enumerate(solution):
                    self.result_text.insert(tk.END, f"Bước {step}")
                    if node.action:
                        self.result_text.insert(tk.END, f" | Dịch chuyển: {node.action} (H: {node.heuristic})")
                    self.result_text.insert(tk.END, "\n")
                    for row in node.state:
                        self.result_text.insert(tk.END, f"  {row}\n")
                    self.result_text.insert(tk.END, "\n")

                self.draw_puzzle(solution[-1].state, tile_bg="#10b981", text_fg="#ffffff")
                self.canvas.config(bg="#d1fae5")
                
                self.is_running = False
                self.solve_button.config(state=tk.NORMAL)
                return

            self.root.after(50, self.process_next_step) 
            
        except StopIteration:
            end_time = time.time()
            self.status_label.config(text="Bị kẹt cục bộ")
            self.canvas.config(bg="#fee2e2")
            
            if 'current_node' in locals() and current_node:
                self.draw_puzzle(current_node.state, tile_bg="#ef4444", text_fg="#ffffff")
            
            self.result_text.insert(tk.END, " THUẬT TOÁN BỊ KẸT\n")
            self.result_text.insert(tk.END, "Trạng thái này không còn ô nào có khoảng cách Manhattan ngắn hơn nó nữa")
            
            self.is_running = False
            self.solve_button.config(state=tk.NORMAL)


if __name__ == "__main__":
    window = tk.Tk()  
    app = PuzzleApp(window)
    window.mainloop()