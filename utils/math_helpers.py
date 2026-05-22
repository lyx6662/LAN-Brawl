"""Vector math and utility functions."""
import math


def lerp(a, b, t):
    return a + (b - a) * t


def clamp(value, min_val, max_val):
    return max(min_val, min(max_val, value))


def vec2_add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def vec2_sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def vec2_scale(v, s):
    return (v[0] * s, v[1] * s)


def vec2_length(v):
    return math.sqrt(v[0] * v[0] + v[1] * v[1])


def vec2_normalize(v):
    length = vec2_length(v)
    if length < 0.0001:
        return (0.0, 0.0)
    return (v[0] / length, v[1] / length)


def vec2_from_angle(angle_deg, magnitude=1.0):
    rad = math.radians(angle_deg)
    return (math.cos(rad) * magnitude, -math.sin(rad) * magnitude)


def rects_overlap(a, b):
    """Check if two pygame Rects overlap."""
    return a.colliderect(b)


def point_in_rect(point, rect):
    return rect.collidepoint(point)
