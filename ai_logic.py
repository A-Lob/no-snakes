import random
import heapq
from collections import deque

class SnakeBrain:
    def get_next_move(self, start_pos, target_pos, obstacles, grid_width, grid_height, current_direction):
        return 0, 0

    def get_idle_move(self, head, body_obstacles_list, grid_w, grid_h, current_direction):
        return 0, 0


class EasyBrain(SnakeBrain):
    """
    El modo más fácil de todos, solamente reduce la distancia actual de la serpiente a la fruta en cada paso.
    En Idle hace movimientos aleatorios evitando chocarse, pero se encierra solo con facilidad.
    """

    def get_next_move(self, head, target, body_obstacles, grid_w, grid_h, current_direction):
        x, y = head

        possible_moves = [
            (0, -1),
            (0, 1),
            (-1, 0),
            (1, 0)
        ]

        safe_moves = []

        for dx, dy in possible_moves:
            nx, ny = x + dx, y + dy
            if (dx, dy) == (-current_direction[0], -current_direction[1]):
                continue
            if nx < 0 or nx >= grid_w or ny < 0 or ny >= grid_h:
                continue
            if [nx, ny] in body_obstacles:
                continue
            safe_moves.append((dx, dy))

        if not safe_moves:
            return 0, 0

        best_move = None
        min_distance = float('inf')

        for dx, dy in safe_moves:
            nx, ny = x + dx, y + dy
            distance = abs(target[0] - nx) + abs(target[1] - ny)

            if distance < min_distance:
                min_distance = distance
                best_move = (dx, dy)

        return best_move

    def get_idle_move(self, head, body_obstacles_list, grid_w, grid_h, current_direction):
        x, y = head
        possible_moves = [(0, -1), (0, 1), (-1, 0), (1, 0)]
        safe_moves = []

        for dx, dy in possible_moves:
            nx, ny = x + dx, y + dy
            if (dx, dy) == (-current_direction[0], -current_direction[1]): continue
            if nx < 0 or nx >= grid_w or ny < 0 or ny >= grid_h: continue
            if [nx, ny] in body_obstacles_list: continue

            safe_moves.append((dx, dy))

        if safe_moves:
            return random.choice(safe_moves)

        return 0, 0


class MediumBrain(SnakeBrain):
    """
    Busca el camino más corto a la fruta, evitando obstaculos. En Idle busca seguir su cola para evitar encerrarse.
    """

    def get_next_move(self, head, target, body_obstacles, grid_w, grid_h, current_direction):
        start = tuple(head)
        goal = tuple(target)

        # Uso de set para una búsqueda más rápida
        obstacles_set = set(tuple(pos) for pos in body_obstacles)

        path = self.bfs(start, goal, obstacles_set, grid_w, grid_h)

        if path and len(path) > 1:
            next_step = path[1]
            move_x = next_step[0] - head[0]
            move_y = next_step[1] - head[1]
            return move_x, move_y

        return 0, 0

    def get_idle_move(self, head, body_obstacles_list, grid_w, grid_h, current_direction):
        start = tuple(head)
        tail_target = tuple(body_obstacles_list[-1])

        obstacles_set = set(tuple(pos) for pos in body_obstacles_list)
        if tail_target in obstacles_set:
            obstacles_set.remove(tail_target)

        path = self.bfs(start, tail_target, obstacles_set, grid_w, grid_h)

        if path and len(path) > 1:
            next_step = path[1]
            return next_step[0] - head[0], next_step[1] - head[1]

        x, y = head
        for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0)]:
            nx, ny = x + dx, y + dy
            if (dx, dy) == (-current_direction[0], -current_direction[1]): continue
            if 0 <= nx < grid_w and 0 <= ny < grid_h and (nx, ny) not in obstacles_set:
                return dx, dy
        return 0, 0

    def bfs(self, start, goal, obstacles, width, height):
        queue = deque([(start, [start])])
        visited = {start}

        while queue:
            current_pos, path = queue.popleft()

            if current_pos == goal:
                return path

            x, y = current_pos
            neighbors = [(x, y - 1), (x, y + 1), (x - 1, y), (x + 1, y)]

            for nx, ny in neighbors:
                if 0 <= nx < width and 0 <= ny < height:
                    next_node = (nx, ny)
                    if next_node not in obstacles and next_node not in visited:
                        visited.add(next_node)
                        new_path = list(path)
                        new_path.append(next_node)
                        queue.append((next_node, new_path))

        return None

class HardBrain(SnakeBrain):
    """
    Busca el camino más óptimo a la fruta, verifica que el camino a la fruta tenga una salida, si no existe tal camino
    persigue su cola. En Idle busca la mejor ruta para llegar a su cola.
    """

    def get_next_move(self, head, target, body_obstacles_list, grid_w, grid_h, current_direction):
        start = tuple(head)
        goal = tuple(target)
        current_tail = tuple(body_obstacles_list[-1])

        current_obstacles_set = set(tuple(pos) for pos in body_obstacles_list)

        path_to_fruit = self.a_star(start, goal, current_obstacles_set, grid_w, grid_h)

        if path_to_fruit and len(path_to_fruit) > 1:
            # Simula el camino para ver si es seguro.
            if self.is_path_safe_after_eating(path_to_fruit, body_obstacles_list, grid_w, grid_h):
                return self.get_step_from_path(start, path_to_fruit)


        obstacles_without_tail = current_obstacles_set.copy()
        if current_tail in obstacles_without_tail:
            obstacles_without_tail.remove(current_tail)

        path_to_tail = self.a_star(start, current_tail, obstacles_without_tail, grid_w, grid_h)

        if path_to_tail and len(path_to_tail) > 1:
            return self.get_step_from_path(start, path_to_tail)

        return self.get_any_valid_move(start, current_obstacles_set, grid_w, grid_h)

    def get_idle_move(self, head, body_obstacles_list, grid_w, grid_h, current_direction):
        start = tuple(head)
        tail_target = tuple(body_obstacles_list[-1])

        obstacles_set = set(tuple(pos) for pos in body_obstacles_list)
        if tail_target in obstacles_set:
            obstacles_set.remove(tail_target)

        path = self.a_star(start, tail_target, obstacles_set, grid_w, grid_h)

        if path and len(path) > 1:
            return self.get_step_from_path(start, path)

        return self.get_any_valid_move(start, obstacles_set, grid_w, grid_h)

    def is_path_safe_after_eating(self, path_to_fruit, current_body_list, w, h):
        current_length = len(current_body_list)
        future_length = current_length + 1

        new_segments = path_to_fruit[::-1]
        old_body_segments = current_body_list[1:]

        full_virtual_history = new_segments + old_body_segments
        actual_future_body = full_virtual_history[:future_length]


        future_head = tuple(actual_future_body[0])
        future_tail = tuple(actual_future_body[-1])

        future_obstacles = set(tuple(pos) for pos in actual_future_body)

        if future_head in future_obstacles: future_obstacles.remove(future_head)
        if future_tail in future_obstacles: future_obstacles.remove(future_tail)

        escape_path = self.a_star(future_head, future_tail, future_obstacles, w, h)

        return escape_path is not None

    def get_step_from_path(self, current, path):
        next_step = path[1]
        return next_step[0] - current[0], next_step[1] - current[1]

    def get_any_valid_move(self, head, obstacles, w, h):
        x, y = head
        neighbors = [(x, y - 1), (x, y + 1), (x - 1, y), (x + 1, y)]
        for nx, ny in neighbors:
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in obstacles:
                return nx - x, ny - y
        return 0, 0

    def a_star(self, start, goal, obstacles, width, height):
        """
        Algoritmo A* (A-Star).
        f_score = g_score (coste real) + h_score (heurística/estimación)
        """
        open_set = []
        heapq.heappush(open_set, (0, start))

        came_from = {}

        g_score = {start: 0}

        f_score = {start: self.heuristic(start, goal)}

        open_set_hash = {start}

        while open_set:
            current = heapq.heappop(open_set)[1]
            open_set_hash.remove(current)

            if current == goal:
                return self.reconstruct_path(came_from, current)

            x, y = current
            neighbors = [(x, y - 1), (x, y + 1), (x - 1, y), (x + 1, y)]

            for neighbor in neighbors:
                nx, ny = neighbor

                if not (0 <= nx < width and 0 <= ny < height):
                    continue
                if neighbor in obstacles:
                    continue

                tentative_g_score = g_score[current] + 1

                if tentative_g_score < g_score.get(neighbor, float('inf')):
                    came_from[neighbor] = current
                    g_score[neighbor] = tentative_g_score
                    f = tentative_g_score + self.heuristic(neighbor, goal)
                    f_score[neighbor] = f

                    if neighbor not in open_set_hash:
                        heapq.heappush(open_set, (f, neighbor))
                        open_set_hash.add(neighbor)

        return None

    def heuristic(self, a, b):
        # Distancia Manhattan |x1-x2| + |y1-y2|
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def reconstruct_path(self, came_from, current):
        total_path = [current]
        while current in came_from:
            current = came_from[current]
            total_path.append(current)
        return total_path[::-1]