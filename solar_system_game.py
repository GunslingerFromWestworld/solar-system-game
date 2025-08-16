import pygame
import math
import sys

# Initialize Pygame
pygame.init()

# Constants
WINDOW_WIDTH = 1400
WINDOW_HEIGHT = 900
CENTER_X = WINDOW_WIDTH // 2
CENTER_Y = WINDOW_HEIGHT // 2

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
BLUE = (0, 100, 255)
RED = (255, 0, 0)
BROWN = (139, 69, 19)
GREEN = (0, 255, 0)
PURPLE = (128, 0, 128)
CYAN = (0, 255, 255)
GRAY = (128, 128, 128)
LIGHT_BLUE = (173, 216, 230)

class Planet:
    def __init__(self, name, distance, size, color, orbital_period, real_size_km):
        self.name = name
        self.distance = distance  # Distance from sun in pixels
        self.size = size  # Visual size in pixels
        self.color = color
        self.orbital_period = orbital_period  # Time for one orbit (relative to Earth)
        self.real_size_km = real_size_km  # Real diameter in km
        self.angle = 0  # Current position in orbit
        self.trail = []  # Orbital trail
        self.selected = False
        
    def update(self, time_speed):
        # Update orbital position
        self.angle += (360 / self.orbital_period) * time_speed
        self.angle = self.angle % 360
        
        # Calculate position
        rad = math.radians(self.angle)
        self.x = CENTER_X + self.distance * math.cos(rad)
        self.y = CENTER_Y + self.distance * math.sin(rad)
        
        # Add to trail
        self.trail.append((int(self.x), int(self.y)))
        if len(self.trail) > 200:  # Limit trail length
            self.trail.pop(0)
    
    def draw(self, screen, show_orbits=True, show_trails=True, font=None):
        # Draw orbital path
        if show_orbits:
            pygame.draw.circle(screen, GRAY, (CENTER_X, CENTER_Y), self.distance, 1)
        
        # Draw trail
        if show_trails and len(self.trail) > 1:
            for i in range(1, len(self.trail)):
                alpha = int(255 * (i / len(self.trail)))
                trail_color = tuple(min(255, c + alpha//3) for c in self.color)
                pygame.draw.circle(screen, trail_color, self.trail[i], max(1, self.size//4))
        
        # Draw planet
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.size)
        
        # Highlight if selected
        if self.selected:
            pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), self.size + 3, 2)
        
        # Draw planet name label
        if font:
            name_color = WHITE if not self.selected else YELLOW
            name_text = font.render(self.name, True, name_color)
            # Position label to the right of the planet
            label_x = int(self.x) + self.size + 8
            label_y = int(self.y) - 8
            
            # Keep labels on screen
            if label_x + name_text.get_width() > WINDOW_WIDTH - 10:
                label_x = int(self.x) - name_text.get_width() - self.size - 8
            if label_y < 10:
                label_y = int(self.y) + self.size + 5
            
            screen.blit(name_text, (label_x, label_y))
    
    def is_clicked(self, mouse_pos):
        distance = math.sqrt((mouse_pos[0] - self.x)**2 + (mouse_pos[1] - self.y)**2)
        return distance <= self.size + 5

class SolarSystemGame:
    def __init__(self):
        self.time_speed = 0.1  # Speed of time passage
        self.paused = False
        self.show_orbits = True
        self.show_trails = True
        self.show_info = True
        self.selected_planet = None
        self.scale_mode = "visual"  # "visual" or "realistic"
        
        # Create planets with realistic orbital periods (Earth = 1 year)
        self.planets = [
            Planet("Mercury", 80, 4, ORANGE, 0.24, 4879),
            Planet("Venus", 110, 6, YELLOW, 0.62, 12104),
            Planet("Earth", 150, 7, BLUE, 1.0, 12756),
            Planet("Mars", 190, 5, RED, 1.88, 6792),
            Planet("Jupiter", 280, 20, BROWN, 11.86, 142984),
            Planet("Saturn", 350, 17, PURPLE, 29.46, 120536),
            Planet("Uranus", 420, 12, CYAN, 84.01, 51118),
            Planet("Neptune", 480, 11, LIGHT_BLUE, 164.8, 49528)
        ]
        
        # Sun
        self.sun_size = 25
        
        # Time tracking
        self.earth_years = 0
        
    def handle_click(self, mouse_pos):
        # Check if any planet was clicked
        for planet in self.planets:
            if planet.is_clicked(mouse_pos):
                # Deselect all planets first
                for p in self.planets:
                    p.selected = False
                # Select clicked planet
                planet.selected = True
                self.selected_planet = planet
                return
        
        # If no planet clicked, deselect all
        for planet in self.planets:
            planet.selected = False
        self.selected_planet = None
    
    def update(self):
        if not self.paused:
            # Update all planets
            for planet in self.planets:
                planet.update(self.time_speed)
            
            # Track Earth years
            self.earth_years += self.time_speed / 365.25
    
    def draw_sun(self, screen, font=None):
        # Draw sun with glow effect
        for i in range(5):
            glow_size = self.sun_size + i * 3
            glow_alpha = 50 - i * 10
            glow_color = (255, 255 - i * 20, 0)
            pygame.draw.circle(screen, glow_color, (CENTER_X, CENTER_Y), glow_size)
        
        # Main sun
        pygame.draw.circle(screen, YELLOW, (CENTER_X, CENTER_Y), self.sun_size)
        
        # Draw Sun label
        if font:
            sun_text = font.render("Sun", True, YELLOW)
            label_x = CENTER_X - sun_text.get_width() // 2
            label_y = CENTER_Y + self.sun_size + 10
            screen.blit(sun_text, (label_x, label_y))
    
    def draw_ui(self, screen, font):
        # Time controls
        time_text = font.render(f"Time Speed: {self.time_speed:.2f}x", True, WHITE)
        screen.blit(time_text, (20, 20))
        
        years_text = font.render(f"Earth Years: {self.earth_years:.2f}", True, WHITE)
        screen.blit(years_text, (20, 50))
        
        status = "PAUSED" if self.paused else "RUNNING"
        status_color = RED if self.paused else GREEN
        status_text = font.render(f"Status: {status}", True, status_color)
        screen.blit(status_text, (20, 80))
        
        # Controls
        controls = [
            "Controls:",
            "SPACE - Pause/Resume",
            "+/- - Adjust Time Speed",
            "O - Toggle Orbits",
            "T - Toggle Trails",
            "I - Toggle Info Panel",
            "R - Reset Simulation",
            "Click planets for details",
            "ESC - Quit"
        ]
        
        start_y = WINDOW_HEIGHT - 250
        for i, text in enumerate(controls):
            color = YELLOW if i == 0 else WHITE
            control_text = font.render(text, True, color)
            screen.blit(control_text, (20, start_y + i * 25))
        
        # Planet info panel
        if self.show_info:
            info_x = WINDOW_WIDTH - 350
            info_y = 20
            
            # Background for info panel
            pygame.draw.rect(screen, (0, 0, 0, 128), (info_x - 10, info_y - 10, 340, 400))
            
            if self.selected_planet:
                planet = self.selected_planet
                info_lines = [
                    f"Selected: {planet.name}",
                    f"Distance from Sun: {planet.distance} pixels",
                    f"Real Diameter: {planet.real_size_km:,} km",
                    f"Orbital Period: {planet.orbital_period:.2f} Earth years",
                    f"Current Position: {planet.angle:.1f}°",
                    "",
                    "Interesting Facts:",
                ]
                
                # Add planet-specific facts
                facts = self.get_planet_facts(planet.name)
                info_lines.extend(facts)
                
            else:
                info_lines = [
                    "Solar System Explorer",
                    "",
                    "Click on any planet to see details!",
                    "",
                    "Our Solar System:",
                    "• 8 planets orbit the Sun",
                    "• Inner planets are rocky",
                    "• Outer planets are gas giants",
                    "• Each has unique characteristics",
                    "",
                    "Orbital Mechanics:",
                    "• Closer planets orbit faster",
                    "• Distance affects orbital period",
                    "• Gravity keeps planets in orbit",
                    "",
                    f"Scale: {self.scale_mode.title()} sizing"
                ]
            
            for i, line in enumerate(info_lines):
                if line == "":
                    continue
                color = YELLOW if "Selected:" in line or line == "Solar System Explorer" else WHITE
                if line.startswith("•") or line.startswith("Interesting Facts:"):
                    color = GREEN
                info_text = font.render(line, True, color)
                screen.blit(info_text, (info_x, info_y + i * 22))
    
    def get_planet_facts(self, planet_name):
        facts = {
            "Mercury": [
                "• Closest to the Sun",
                "• Extreme temperature swings",
                "• No atmosphere",
                "• Fastest orbital speed"
            ],
            "Venus": [
                "• Hottest planet (462°C)",
                "• Thick, toxic atmosphere",
                "• Rotates backwards",
                "• Called 'Evening Star'"
            ],
            "Earth": [
                "• Only known planet with life",
                "• 71% covered by water",
                "• Has one natural satellite",
                "• Perfect distance from Sun"
            ],
            "Mars": [
                "• The 'Red Planet'",
                "• Has polar ice caps",
                "• Largest volcano in solar system",
                "• Two small moons"
            ],
            "Jupiter": [
                "• Largest planet",
                "• Great Red Spot storm",
                "• Over 80 known moons",
                "• Could fit all other planets inside"
            ],
            "Saturn": [
                "• Famous ring system",
                "• Less dense than water",
                "• Over 80 known moons",
                "• Titan has thick atmosphere"
            ],
            "Uranus": [
                "• Tilted on its side (98°)",
                "• Made of ice and rock",
                "• Faint ring system",
                "• 27 known moons"
            ],
            "Neptune": [
                "• Windiest planet (2,100 km/h)",
                "• Deep blue color",
                "• Farthest from Sun",
                "• 14 known moons"
            ]
        }
        return facts.get(planet_name, ["• No facts available"])

def main():
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Solar System Explorer - Educational Simulation")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 20)
    
    game = SolarSystemGame()
    
    running = True
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:  # Pause/Resume
                    game.paused = not game.paused
                elif event.key == pygame.K_PLUS or event.key == pygame.K_EQUALS:  # Increase speed
                    game.time_speed = min(2.0, game.time_speed + 0.05)
                elif event.key == pygame.K_MINUS:  # Decrease speed
                    game.time_speed = max(0.01, game.time_speed - 0.05)
                elif event.key == pygame.K_o:  # Toggle orbits
                    game.show_orbits = not game.show_orbits
                elif event.key == pygame.K_t:  # Toggle trails
                    game.show_trails = not game.show_trails
                elif event.key == pygame.K_i:  # Toggle info
                    game.show_info = not game.show_info
                elif event.key == pygame.K_r:  # Reset
                    game = SolarSystemGame()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left click
                    game.handle_click(event.pos)
        
        # Update game
        game.update()
        
        # Clear screen
        screen.fill(BLACK)
        
        # Draw everything
        game.draw_sun(screen, font)
        
        for planet in game.planets:
            planet.draw(screen, game.show_orbits, game.show_trails, font)
        
        game.draw_ui(screen, font)
        
        pygame.display.flip()
        clock.tick(60)  # 60 FPS
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
