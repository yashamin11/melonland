"""
Test suite for MelonLand
Covers: GlobalSettings, Player, FixedObstacle, MovingObstacle, Level
"""
import os
import sys
import unittest
from unittest.mock import MagicMock

# ── Make sure imports resolve from this directory ────────────────────────────
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# ── Mock pygame before any game module is imported ───────────────────────────
# Player/FixedObstacle/MovingObstacle call pygame.image.load in __init__,
# and level.py calls it at module level, so the mock must be in place first.

mock_surface = MagicMock()
# int(0.70*80)=56, int(0.95*80)=76 — used by Player to set width/height
mock_surface.get_size.return_value = (56, 76)

mock_pygame = MagicMock()
mock_pygame.image.load.return_value = mock_surface
mock_pygame.transform.scale.return_value = mock_surface
mock_pygame.transform.flip.return_value = mock_surface
mock_pygame.font.Font.return_value = MagicMock()

sys.modules["pygame"] = mock_pygame
sys.modules["pygame.image"] = mock_pygame.image
sys.modules["pygame.transform"] = mock_pygame.transform
sys.modules["pygame.font"] = mock_pygame.font
sys.modules["pygame.display"] = mock_pygame.display
sys.modules["pygame.time"] = mock_pygame.time
sys.modules["pygame.event"] = mock_pygame.event

# ── Game imports (after mock) ─────────────────────────────────────────────────
from config import GlobalSettings          # noqa: E402
from player import Player                  # noqa: E402
from fixedObstacle import FixedObstacle    # noqa: E402
from movingObstacle import MovingObstacle  # noqa: E402
from level import Level                    # noqa: E402


# ── Helpers ───────────────────────────────────────────────────────────────────
def make_win():
    return MagicMock()


def make_obstacle(x, y, width, height):
    obs = MagicMock()
    obs.x = x
    obs.y = y
    obs.width = width
    obs.height = height
    return obs


# ═════════════════════════════════════════════════════════════════════════════
# 1. GlobalSettings
# ═════════════════════════════════════════════════════════════════════════════
class TestGlobalSettings(unittest.TestCase):

    def setUp(self):
        self.gs = GlobalSettings()

    # ── Basic identity ────────────────────────────────────────────────────
    def test_title(self):
        self.assertEqual(self.gs.title, "MelonLand")

    def test_number_of_levels(self):
        self.assertEqual(self.gs.noOfLvls, 5)

    # ── Grid configuration ────────────────────────────────────────────────
    def test_grid_factors(self):
        self.assertEqual(self.gs.xFactor, 80)
        self.assertEqual(self.gs.yFactor, 80)

    def test_grid_dimensions(self):
        self.assertEqual(self.gs.rows, 10)
        self.assertEqual(self.gs.cols, 10)

    def test_screen_width(self):
        # (cols + 1) * xFactor  →  11 * 80 = 880
        self.assertEqual(self.gs.screenWidth, (self.gs.cols + 1) * self.gs.xFactor)

    def test_screen_height(self):
        # (rows + 2) * yFactor  →  12 * 80 = 960
        self.assertEqual(self.gs.screenHeight, (self.gs.rows + 2) * self.gs.yFactor)

    # ── Scoring constants ─────────────────────────────────────────────────
    def test_fixed_obstacle_score(self):
        self.assertEqual(self.gs.fobsScore, 5)

    def test_moving_obstacle_score(self):
        self.assertEqual(self.gs.mobsScore, 10)

    def test_completion_bonus(self):
        self.assertEqual(self.gs.completeScore, 25)

    def test_time_penalty(self):
        self.assertEqual(self.gs.timePenalty, 2)

    def test_dying_penalty(self):
        self.assertEqual(self.gs.dyingPenalty, 50)

    # ── Colours ───────────────────────────────────────────────────────────
    def test_color_black(self):
        self.assertEqual(self.gs.black, (0, 0, 0))

    def test_color_white(self):
        self.assertEqual(self.gs.white, (255, 255, 255))

    def test_color_green(self):
        self.assertEqual(self.gs.green, (0, 255, 0))

    def test_color_red(self):
        self.assertEqual(self.gs.red, (255, 0, 0))

    # ── Asset paths ───────────────────────────────────────────────────────
    def test_player1_image_path(self):
        self.assertIn("Player1.png", self.gs.p1Image)

    def test_player2_image_path(self):
        self.assertIn("Player2.png", self.gs.p2Image)

    def test_void_image_path(self):
        self.assertIn("Void.png", self.gs.voidImage)

    def test_knife_image_path(self):
        self.assertIn("KnifeRight.png", self.gs.knifeRightImage)

    # ── UI messages ───────────────────────────────────────────────────────
    def test_start_screen_title_matches_game_title(self):
        self.assertEqual(self.gs.startScreenMsg1, self.gs.title)

    def test_start_screen_space_prompt(self):
        self.assertIn("Space", self.gs.startScreenMsg2)

    def test_start_screen_arrow_keys_hint(self):
        self.assertIn("arrow", self.gs.startScreenMsg3.lower())

    def test_end_screen_game_over(self):
        self.assertEqual(self.gs.endScreenMsg1, "Game Over")


# ═════════════════════════════════════════════════════════════════════════════
# 2. Player
# ═════════════════════════════════════════════════════════════════════════════
class TestPlayer(unittest.TestCase):

    def _make_player(self, no=1, x=0, y=0):
        return Player(make_win(), x, y, no)

    # ── Initialisation ────────────────────────────────────────────────────
    def test_initial_score_is_zero(self):
        self.assertEqual(self._make_player().score, 0)

    def test_initial_not_invincible(self):
        self.assertFalse(self._make_player().isInvincible)

    def test_initial_grid_coords_zero(self):
        p = self._make_player()
        self.assertEqual(p.gridX, 0)
        self.assertEqual(p.gridY, 0)

    def test_player_number_stored(self):
        self.assertEqual(self._make_player(1).no, 1)
        self.assertEqual(self._make_player(2).no, 2)

    def test_velocity_equals_grid_factor(self):
        gs = GlobalSettings()
        p = self._make_player()
        self.assertEqual(p.xVel, gs.xFactor)
        self.assertEqual(p.yVel, gs.yFactor)

    # ── Movement – position ───────────────────────────────────────────────
    def test_move_up_decrements_y(self):
        p = self._make_player()
        y_before = p.y
        p.move("up")
        self.assertEqual(p.y, y_before - p.yVel)

    def test_move_down_increments_y(self):
        p = self._make_player()
        y_before = p.y
        p.move("down")
        self.assertEqual(p.y, y_before + p.yVel)

    def test_move_left_decrements_x(self):
        p = self._make_player()
        x_before = p.x
        p.move("left")
        self.assertEqual(p.x, x_before - p.xVel)

    def test_move_right_increments_x(self):
        p = self._make_player()
        x_before = p.x
        p.move("right")
        self.assertEqual(p.x, x_before + p.xVel)

    def test_move_up_updates_gridY(self):
        p = self._make_player()
        p.move("up")
        self.assertEqual(p.gridY, -p.yVel)

    def test_move_down_updates_gridY(self):
        p = self._make_player()
        p.move("down")
        self.assertEqual(p.gridY, p.yVel)

    def test_left_right_do_not_change_gridY(self):
        p = self._make_player()
        p.move("left")
        p.move("right")
        self.assertEqual(p.gridY, 0)

    # ── Scoring – Player 1 moving UP ─────────────────────────────────────
    # gridY starts at 0.
    # Step 1: gridY = -80  →  (-80 // 80) % 2 = (-1) % 2 = 1 (odd)  → +fobsScore
    # Step 2: gridY = -160 →  (-160//80) % 2 = (-2) % 2 = 0 (even) → +mobsScore
    def test_p1_up_step1_earns_fobs_score(self):
        gs = GlobalSettings()
        p = self._make_player(1)
        p.move("up")
        self.assertEqual(p.score, gs.fobsScore)

    def test_p1_up_step2_earns_mobs_score(self):
        gs = GlobalSettings()
        p = self._make_player(1)
        p.move("up")
        p.move("up")
        self.assertEqual(p.score, gs.fobsScore + gs.mobsScore)

    # ── Scoring – Player 1 moving DOWN (penalty, moving backwards) ────────
    # Step 1: gridY = 80  → 1 (odd) → -mobsScore
    # Step 2: gridY = 160 → 0 (even)→ -fobsScore
    def test_p1_down_step1_loses_mobs_score(self):
        gs = GlobalSettings()
        p = self._make_player(1)
        p.move("down")
        self.assertEqual(p.score, -gs.mobsScore)

    def test_p1_down_step2_loses_fobs_score(self):
        gs = GlobalSettings()
        p = self._make_player(1)
        p.move("down")
        p.move("down")
        self.assertEqual(p.score, -gs.mobsScore - gs.fobsScore)

    # ── Scoring – Player 2 moving DOWN ───────────────────────────────────
    # Player 2 starts at top and moves down, so "down" earns points.
    # Step 1: gridY = 80  → 1 (odd) → +fobsScore
    # Step 2: gridY = 160 → 0 (even)→ +mobsScore
    def test_p2_down_step1_earns_fobs_score(self):
        gs = GlobalSettings()
        p = self._make_player(2)
        p.move("down")
        self.assertEqual(p.score, gs.fobsScore)

    def test_p2_down_step2_earns_mobs_score(self):
        gs = GlobalSettings()
        p = self._make_player(2)
        p.move("down")
        p.move("down")
        self.assertEqual(p.score, gs.fobsScore + gs.mobsScore)

    # ── Scoring – Player 2 moving UP (penalty) ────────────────────────────
    # Step 1: gridY = -80 → 1 (odd) → -mobsScore
    # Step 2: gridY = -160→ 0 (even)→ -fobsScore
    def test_p2_up_step1_loses_mobs_score(self):
        gs = GlobalSettings()
        p = self._make_player(2)
        p.move("up")
        self.assertEqual(p.score, -gs.mobsScore)

    def test_p2_up_step2_loses_fobs_score(self):
        gs = GlobalSettings()
        p = self._make_player(2)
        p.move("up")
        p.move("up")
        self.assertEqual(p.score, -gs.mobsScore - gs.fobsScore)

    # ── Collision detection ───────────────────────────────────────────────
    # Player is at (12.0, 2.0), width=56, height=76 (from mock get_size)

    def test_is_collided_full_overlap(self):
        p = self._make_player()
        obs = make_obstacle(p.x, p.y, p.width, p.height)
        self.assertTrue(p.isCollided(obs))

    def test_is_collided_partial_overlap_x(self):
        p = self._make_player()
        # Obstacle overlaps by 1 pixel on x axis
        obs = make_obstacle(p.x + p.width - 1, p.y, p.width, p.height)
        self.assertTrue(p.isCollided(obs))

    def test_no_collision_obstacle_right_of_player(self):
        p = self._make_player()
        obs = make_obstacle(p.x + p.width + 1, p.y, p.width, p.height)
        self.assertFalse(p.isCollided(obs))

    def test_no_collision_obstacle_left_of_player(self):
        p = self._make_player()
        obs = make_obstacle(p.x - p.width - 1, p.y, p.width, p.height)
        self.assertFalse(p.isCollided(obs))

    def test_no_collision_obstacle_below_player(self):
        p = self._make_player()
        obs = make_obstacle(p.x, p.y + p.height + 1, p.width, p.height)
        self.assertFalse(p.isCollided(obs))

    def test_no_collision_obstacle_above_player(self):
        p = self._make_player()
        obs = make_obstacle(p.x, p.y - p.height - 1, p.width, p.height)
        self.assertFalse(p.isCollided(obs))

    def test_touching_x_edge_is_collision(self):
        # The game uses strict > so touching boundary IS a collision
        p = self._make_player()
        obs = make_obstacle(p.x + p.width, p.y, p.width, p.height)
        self.assertTrue(p.isCollided(obs))

    def test_touching_y_edge_is_collision(self):
        p = self._make_player()
        obs = make_obstacle(p.x, p.y + p.height, p.width, p.height)
        self.assertTrue(p.isCollided(obs))

    def test_invincible_player_never_collides(self):
        p = self._make_player()
        p.isInvincible = True
        obs = make_obstacle(p.x, p.y, p.width, p.height)
        self.assertFalse(p.isCollided(obs))

    def test_invincible_player_no_collision_even_when_overlapping(self):
        p = self._make_player()
        p.isInvincible = True
        # Obstacle completely contains the player
        obs = make_obstacle(p.x - 10, p.y - 10, p.width + 20, p.height + 20)
        self.assertFalse(p.isCollided(obs))


# ═════════════════════════════════════════════════════════════════════════════
# 3. FixedObstacle
# ═════════════════════════════════════════════════════════════════════════════
class TestFixedObstacle(unittest.TestCase):

    def setUp(self):
        self.gs = GlobalSettings()
        self.win = make_win()

    def test_position_at_origin(self):
        fobs = FixedObstacle(self.win, 0, 0)
        self.assertEqual(fobs.x, 0)
        self.assertEqual(fobs.y, 0)

    def test_position_scaled_by_factor(self):
        fobs = FixedObstacle(self.win, 3, 5)
        self.assertEqual(fobs.x, 5 * self.gs.xFactor)
        self.assertEqual(fobs.y, 3 * self.gs.yFactor)

    def test_x_uses_col(self):
        fobs = FixedObstacle(self.win, 0, 7)
        self.assertEqual(fobs.x, 7 * self.gs.xFactor)

    def test_y_uses_row(self):
        fobs = FixedObstacle(self.win, 4, 0)
        self.assertEqual(fobs.y, 4 * self.gs.yFactor)

    def test_width_equals_x_factor(self):
        fobs = FixedObstacle(self.win, 2, 2)
        self.assertEqual(fobs.width, self.gs.xFactor)

    def test_height_equals_y_factor(self):
        fobs = FixedObstacle(self.win, 2, 2)
        self.assertEqual(fobs.height, self.gs.yFactor)

    def test_row_and_col_stored(self):
        fobs = FixedObstacle(self.win, 4, 7)
        self.assertEqual(fobs.row, 4)
        self.assertEqual(fobs.col, 7)

    def test_color_is_black(self):
        fobs = FixedObstacle(self.win, 1, 1)
        self.assertEqual(fobs.color, (0, 0, 0))


# ═════════════════════════════════════════════════════════════════════════════
# 4. MovingObstacle
# ═════════════════════════════════════════════════════════════════════════════
class TestMovingObstacle(unittest.TestCase):

    def setUp(self):
        self.gs = GlobalSettings()
        self.win = make_win()

    def _make_mobs(self, row=1, col=0, direc=1, vel=3):
        return MovingObstacle(self.win, row, col, direc, vel)

    # ── Initialisation ────────────────────────────────────────────────────
    def test_initial_position_scaled(self):
        mobs = self._make_mobs(row=2, col=3)
        self.assertEqual(mobs.x, 3 * self.gs.xFactor)
        self.assertEqual(mobs.y, 2 * self.gs.yFactor)

    def test_width_and_height_equal_factor(self):
        mobs = self._make_mobs()
        self.assertEqual(mobs.width, self.gs.xFactor)
        self.assertEqual(mobs.height, self.gs.yFactor)

    def test_row_col_direc_stored(self):
        mobs = self._make_mobs(row=3, col=4, direc=0)
        self.assertEqual(mobs.row, 3)
        self.assertEqual(mobs.col, 4)
        self.assertEqual(mobs.direc, 0)

    def test_velocity_stored(self):
        mobs = self._make_mobs(vel=7)
        self.assertEqual(mobs.obsVel, 7)

    # ── Movement ─────────────────────────────────────────────────────────
    def test_move_right_increments_x(self):
        mobs = self._make_mobs(direc=1, vel=4)
        x_before = mobs.x
        mobs.move()
        self.assertEqual(mobs.x, x_before + 4)

    def test_move_left_decrements_x(self):
        mobs = self._make_mobs(direc=0, vel=4)
        x_before = mobs.x
        mobs.move()
        self.assertEqual(mobs.x, x_before - 4)

    def test_move_does_not_change_y(self):
        mobs = self._make_mobs(direc=1)
        y_before = mobs.y
        mobs.move()
        self.assertEqual(mobs.y, y_before)

    def test_move_accumulates_over_multiple_steps(self):
        mobs = self._make_mobs(direc=1, vel=3)
        x_start = mobs.x
        for _ in range(5):
            mobs.move()
        self.assertEqual(mobs.x, x_start + 15)

    # ── Edge wrapping ─────────────────────────────────────────────────────
    def test_right_mover_wraps_when_past_right_edge(self):
        mobs = self._make_mobs(direc=1)
        mobs.x = self.gs.screenWidth + 1
        mobs.checkOnEdge()
        self.assertEqual(mobs.x, -self.gs.xFactor)

    def test_right_mover_no_wrap_exactly_at_boundary(self):
        mobs = self._make_mobs(direc=1)
        mobs.x = self.gs.screenWidth   # strict >, not >=, so no wrap
        mobs.checkOnEdge()
        self.assertEqual(mobs.x, self.gs.screenWidth)

    def test_left_mover_wraps_when_past_left_edge(self):
        mobs = self._make_mobs(direc=0)
        mobs.x = -self.gs.xFactor - 1
        mobs.checkOnEdge()
        self.assertEqual(mobs.x, self.gs.screenWidth)

    def test_left_mover_no_wrap_exactly_at_boundary(self):
        mobs = self._make_mobs(direc=0)
        mobs.x = -self.gs.xFactor     # strict <, not <=, so no wrap
        mobs.checkOnEdge()
        self.assertEqual(mobs.x, -self.gs.xFactor)

    def test_right_mover_ignores_left_exit(self):
        # direc=1 only checks for right-side overflow
        mobs = self._make_mobs(direc=1)
        mobs.x = -self.gs.xFactor - 1
        mobs.checkOnEdge()
        self.assertEqual(mobs.x, -self.gs.xFactor - 1)   # unchanged

    def test_left_mover_ignores_right_exit(self):
        # direc=0 only checks for left-side overflow
        mobs = self._make_mobs(direc=0)
        mobs.x = self.gs.screenWidth + 1
        mobs.checkOnEdge()
        self.assertEqual(mobs.x, self.gs.screenWidth + 1)  # unchanged


# ═════════════════════════════════════════════════════════════════════════════
# 5. Level
# ═════════════════════════════════════════════════════════════════════════════
class TestLevel(unittest.TestCase):

    def setUp(self):
        self.gs = GlobalSettings()
        self.win = make_win()
        self.players = [
            Player(self.win, 0, 0, 1),
            Player(self.win, 0, 0, 2),
        ]

    def _make_level(self, lvl):
        return Level(lvl, self.win, self.players)

    # Rows iterated: 1–9.
    # Even rows (2, 4, 6, 8) → fixed obstacles (4 rows)
    # Odd  rows (1, 3, 5, 7, 9) → moving obstacles (5 rows)
    def _expected_counts(self, lvl):
        diff = lvl + 1
        return 4 * diff, 5 * diff   # (fixed, moving)

    # ── Initialisation ────────────────────────────────────────────────────
    def test_difficulty_equals_lvl_plus_one(self):
        for lvl in range(1, 6):
            self.assertEqual(self._make_level(lvl).diff, lvl + 1)

    def test_initial_obstacle_lists_empty(self):
        lv = self._make_level(1)
        self.assertEqual(lv.movingObstacles, [])
        self.assertEqual(lv.fixedObstacles, [])

    def test_players_reference_stored(self):
        lv = self._make_level(1)
        self.assertIs(lv.players, self.players)

    def test_level_number_stored(self):
        lv = self._make_level(3)
        self.assertEqual(lv.lvl, 3)

    # ── createObstacles ───────────────────────────────────────────────────
    def test_obstacle_count_level_1(self):
        lv = self._make_level(1)
        lv.createObstacles()
        exp_fixed, exp_moving = self._expected_counts(1)
        self.assertEqual(len(lv.fixedObstacles), exp_fixed)
        self.assertEqual(len(lv.movingObstacles), exp_moving)

    def test_obstacle_count_level_2(self):
        lv = self._make_level(2)
        lv.createObstacles()
        exp_fixed, exp_moving = self._expected_counts(2)
        self.assertEqual(len(lv.fixedObstacles), exp_fixed)
        self.assertEqual(len(lv.movingObstacles), exp_moving)

    def test_obstacle_count_level_5(self):
        lv = self._make_level(5)
        lv.createObstacles()
        exp_fixed, exp_moving = self._expected_counts(5)
        self.assertEqual(len(lv.fixedObstacles), exp_fixed)
        self.assertEqual(len(lv.movingObstacles), exp_moving)

    def test_higher_level_has_more_obstacles(self):
        lv1 = self._make_level(1)
        lv1.createObstacles()
        lv3 = self._make_level(3)
        lv3.createObstacles()
        self.assertGreater(len(lv3.fixedObstacles), len(lv1.fixedObstacles))
        self.assertGreater(len(lv3.movingObstacles), len(lv1.movingObstacles))

    def test_obstacle_types_are_correct_classes(self):
        lv = self._make_level(1)
        lv.createObstacles()
        for obs in lv.fixedObstacles:
            self.assertIsInstance(obs, FixedObstacle)
        for obs in lv.movingObstacles:
            self.assertIsInstance(obs, MovingObstacle)

    def test_fixed_obstacles_placed_on_even_rows(self):
        lv = self._make_level(1)
        lv.createObstacles()
        for obs in lv.fixedObstacles:
            self.assertIn(obs.row, [2, 4, 6, 8])

    def test_moving_obstacles_placed_on_odd_rows(self):
        lv = self._make_level(1)
        lv.createObstacles()
        for obs in lv.movingObstacles:
            self.assertIn(obs.row, [1, 3, 5, 7, 9])

    def test_moving_obstacles_velocity_equals_difficulty(self):
        lv = self._make_level(2)
        lv.createObstacles()
        for obs in lv.movingObstacles:
            self.assertEqual(obs.obsVel, lv.diff)

    def test_create_obstacles_called_twice_doubles_count(self):
        # createObstacles appends to existing lists (no auto-reset)
        lv = self._make_level(1)
        lv.createObstacles()
        exp_fixed, exp_moving = self._expected_counts(1)
        lv.createObstacles()
        self.assertEqual(len(lv.fixedObstacles), exp_fixed * 2)
        self.assertEqual(len(lv.movingObstacles), exp_moving * 2)

    # ── destroyObstacles ──────────────────────────────────────────────────
    def test_destroy_after_create_empties_lists(self):
        lv = self._make_level(1)
        lv.createObstacles()
        lv.destroyObstacles()
        self.assertEqual(lv.movingObstacles, [])
        self.assertEqual(lv.fixedObstacles, [])

    def test_destroy_on_empty_level_is_safe(self):
        lv = self._make_level(1)
        lv.destroyObstacles()   # Should not raise
        self.assertEqual(lv.movingObstacles, [])
        self.assertEqual(lv.fixedObstacles, [])

    def test_create_after_destroy_repopulates(self):
        lv = self._make_level(1)
        lv.createObstacles()
        lv.destroyObstacles()
        lv.createObstacles()
        exp_fixed, exp_moving = self._expected_counts(1)
        self.assertEqual(len(lv.fixedObstacles), exp_fixed)
        self.assertEqual(len(lv.movingObstacles), exp_moving)


if __name__ == "__main__":
    unittest.main(verbosity=2)
