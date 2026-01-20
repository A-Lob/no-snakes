class Snake:
    def __init__(self, brain_strategy):
        self.body = [[5, 5], [4, 5], [3, 5]]
        self.brain = brain_strategy
        self.direction = (1, 0)
        self.color_head = (120, 255, 120)
        self.color_tail = (10, 80, 10)

    @property
    def head(self):
        return self.body[0]

    def get_target_fruit(self, fruits):
        if not fruits:
            return None
        return min(fruits, key=lambda f: abs(f[0] - self.head[0]) + abs(f[1] - self.head[1]))

    def think(self, fruits, grid_w, grid_h):
        obstacles = self.body[1:]

        target = self.get_target_fruit(fruits)

        if target:
            next_move = self.brain.get_next_move(
                self.head, target, obstacles, grid_w, grid_h, self.direction
            )
        else:
            next_move = self.brain.get_idle_move(
                self.head, self.body, grid_w, grid_h, self.direction
            )

        if next_move != (0, 0):
            self.direction = next_move

        return self.direction

    def move(self, grow=False):
        new_head = [self.head[0] + self.direction[0],
                    self.head[1] + self.direction[1]]

        self.body.insert(0, new_head)

        if not grow:
            self.body.pop()

        return new_head

    def reset(self):
        self.body = [[5, 5], [4, 5], [3, 5]]
        self.direction = (1, 0)