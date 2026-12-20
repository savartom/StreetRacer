"""Arcade tyre model. Steer the velocity vector independently of engine thrust."""
from dataclasses import dataclass
from scripts.game.descent import TUNE, resistance
import math
from pygame.math import Vector2 as Vec


@dataclass(frozen=True)
class Handling:
    drive: str
    front: float      # steering response
    rear: float       # lateral recovery rate
    recovery: float   # duration of the grip transition after release
    slip: float       # yaw gain during a slide
    bounce: float
    slide_drag: float = 1.0
    slide_yaw: float = .33


PROFILES = {
    'subaru_impreza_gc8': Handling('AWD',13,19,.68,.15,.12),
    'nissan_gt-r_r32': Handling('AWD',12,17,.81,.21,.13),
    'honda_s2000': Handling('RWD',13,8.7,1.14,.42,.13),
    'honda_civic_eg6': Handling('FWD', 13, 16, .69, .19, .12),
    'mazda_rx-7': Handling('RWD', 11, 9.0, 1.18, .38, .13),
    'mitsubishi_evo_iii': Handling('AWD', 12, 19, .62, .15, .12),
    'toyota_ae86': Handling('RWD', 10, 9.2, 1.15, .43, .13, slide_drag=.76, slide_yaw=.45),
    'ford_f-150': Handling('RWD', 6, 9, 1.0, .30, .11),
    'toyota_land_cruiser': Handling('AWD', 7, 14, .65, .12, .10),
    'hyundai_creta': Handling('FWD', 10, 15, .55, .08, .14),
    'dodge_challenger': Handling('RWD', 8, 8, 1.35, .50, .15),
    'nissan_skyline_r34': Handling('AWD', 13, 20, .70, .12, .14),
    'lamborghini_aventador': Handling('AWD', 10, 17, .85, .20, .13),
}
# grip, rolling drag, power
TERRAIN = {'asphalt': (1., 1., 1.), 'grass': (.55, 3.2, .54), 'dirt': (.72, 2., .77)}
SPEED_UNIT = 170


class Dynamics:
    def __init__(self, name):
        self.profile = PROFILES[name]
        self.slide = self.yaw = self.slip_angle = 0.
        self.surface = 'asphalt'

    def integrate(self, car, dt, throttle, steering, brake):
        spec, tune = car.spec, self.profile
        grip, drag, power = TERRAIN[self.surface]
        if getattr(car.app,'weather',0) & 2:
            grip *= .79
            power *= .82 if throttle < 0 else .94
        forward = Vec(0, -1).rotate_rad(car.heading)
        speed = car.velocity.length()
        longitudinal = car.velocity.dot(forward)
        direction = -1 if longitudinal < 0 else 1
        slope = getattr(car.app.scene,'descent',None)
        recovery = tune.recovery
        if slope:
            recovery *= 1 + .15*max(0,min(1,(1350-TUNE[car.name][0])/390))
        # A tap breaks rear traction. Holding the brake also slows the car.
        if brake and speed > 65:
            self.slide = 1.
        else:
            self.slide = max(0., self.slide - dt / recovery)
        if speed < 35:
            self.slide = 0.
        drift = self.slide
        loss = 1 - drift * (1 - tune.slide_drag)
        turn = steering * direction * min(1., speed / 105)
        target = turn * spec['step_rotation_angle'] * 1000 * (1 + drift * tune.slip)
        if slope:
            mass, force, brakes, lateral = TUNE[car.name]
            # Limit yaw by lateral acceleration. Handbrake assists rotation at turn-in.
            limit = 16*9.81*lateral*(1+tune.slide_yaw*drift)/max(1,speed)
            target = max(-limit,min(limit,target))
        if tune.drive == 'FWD':
            # The front tyres share traction between propulsion and steering.
            understeer = (.21 if throttle > 0 else .07) if car.name=='honda_civic_eg6' else .23
            target *= 1 - understeer * min(speed / 500, 1)
        self.yaw += (target * math.sqrt(grip) - self.yaw) * (1 - math.exp(-tune.front * dt))
        angle = car.heading + self.yaw * dt
        car.rot = -math.degrees(angle)
        if not car.app.track.can_turn(car):
            self.yaw = 0.
            car.rot = -math.degrees(car.heading)
        else:
            car.heading = angle

        forward = Vec(0, -1).rotate_rad(car.heading)
        if speed:
            error = math.radians(car.velocity.angle_to(forward * direction))
            error = math.remainder(error, math.tau)
            self.slip_angle = math.degrees(error)
            # Rotate rather than discard lateral momentum. Countersteer catches a slide.
            rate = tune.rear ** (1 - drift) * 1.35 ** drift
            if steering * error * direction < 0:
                rate *= 1.5
            car.velocity.rotate_rad_ip(error * (1 - math.exp(-rate * grip * dt)))
        else:
            self.slip_angle = 0.
        if slope:
            slope.locate(car.pos)
            if car.app.state != 'running':
                return
            braking = throttle*longitudinal < -1
            decel = resistance(speed/16,mass)*drag
            if braking:
                decel += brakes*9.81*grip
            decel += loss * (3.2*brake + (speed/16)*(.12*abs(math.sin(error)) if speed else 0))
            if speed:
                car.velocity *= max(0,1-dt*16*decel/speed)
            nominal = spec['max_speed']*SPEED_UNIT
            if not braking:
                # Match drag at nominal speed on level asphalt. Gravity can still accelerate us.
                drive = force/mass
                if throttle > 0:
                    blend = max(0.,min(1.,(speed/nominal-.80)/.20))
                    drive += blend*(resistance(nominal/16,mass)-drive)
                    drive = max(0.,drive-2.8*max(0.,speed/nominal-1))
                car.velocity += forward*(dt*16*throttle*drive*power)
            if not throttle and not brake:
                car.velocity *= math.exp(-.018*dt)
            car.velocity += slope.tangent*(dt*16*9.81*slope.grade/math.hypot(1,slope.grade))
            cap = nominal*1.35
            if car.velocity.dot(forward)<0:
                cap = spec['reverse_speed']*SPEED_UNIT
            if car.velocity.length_squared()>cap*cap:
                car.velocity.scale_to_length(cap)
            return
        friction = spec['slowdown'] * 1000 * SPEED_UNIT * drag
        friction += speed * (.18 * loss * abs(math.sin(math.radians(self.slip_angle))) + .14 * (drag - 1))
        if brake:
            friction += 95 * loss
        if speed:
            car.velocity *= max(0., 1 - dt * friction / speed)
        thrust = spec['gas'] if throttle > 0 else spec['brake']
        if throttle * direction < 0:
            thrust = max(thrust, .0025)
        car.velocity += forward * (throttle * thrust * 1000 * SPEED_UNIT * power * dt)
        top = spec['max_speed'] if car.velocity.dot(forward) >= 0 else spec['reverse_speed']
        if car.velocity.length_squared() > (top * SPEED_UNIT)**2:
            car.velocity.scale_to_length(top * SPEED_UNIT)
