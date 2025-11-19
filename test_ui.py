#!/usr/bin/env python
"""Simple test to verify pygame window opens"""

import pygame
import sys

print("Testing pygame window...")
pygame.init()

# Create window
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Test Window")

# Bring to front (Windows)
try:
    import os
    if os.name == 'nt':
        import ctypes
        hwnd = pygame.display.get_wm_info()['window']
        ctypes.windll.user32.SetForegroundWindow(hwnd)
        ctypes.windll.user32.ShowWindow(hwnd, 9)
except:
    pass

print("Window created! You should see a black window.")
print("Press any key or close the window to exit.")

# Simple loop
running = True
clock = pygame.time.Clock()
frame = 0

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            running = False
    
    # Fill with color that changes
    frame += 1
    color = ((frame * 2) % 255, 100, 100)
    screen.fill(color)
    
    # Draw text
    font = pygame.font.Font(None, 36)
    text = font.render("If you see this, pygame works!", True, (255, 255, 255))
    screen.blit(text, (50, 50))
    
    pygame.display.flip()
    clock.tick(60)

print("Window closed.")
pygame.quit()

