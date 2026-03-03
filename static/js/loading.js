(function() {
    const style = document.createElement('style');
    style.innerHTML = `
        #loader-wrapper {
            position: fixed;
            top: 0; left: 0;
            width: 100vw; height: 100vh;
            background: #0a0a0f;
            display: flex; flex-direction: column;
            justify-content: center; align-items: center;
            z-index: 999999;
            overflow: hidden;
            transition: opacity 0.6s ease, visibility 0.6s ease;
        }

        /* Subtle animated background glow */
        #loader-wrapper::before {
            content: '';
            position: absolute;
            top: 50%; left: 50%;
            width: 400px; height: 400px;
            background: radial-gradient(circle, rgba(0,212,255,0.08) 0%, transparent 70%);
            transform: translate(-50%, -50%);
            animation: pulseGlow 2s ease-in-out infinite;
        }

        @keyframes pulseGlow {
            0%, 100% { opacity: 0.5; transform: translate(-50%, -50%) scale(1); }
            50% { opacity: 1; transform: translate(-50%, -50%) scale(1.15); }
        }

        .controller-loader {
            position: relative;
            width: 200px;
            text-align: center;
            z-index: 1;
        }

        .xbox-svg {
            width: 160px;
            height: auto;
            filter: drop-shadow(0 0 20px rgba(0,212,255,0.3));
        }

        .controller-outline {
            fill: none;
            stroke: rgba(0,212,255,0.25);
            stroke-width: 1.5;
        }

        .controller-fill {
            fill: #12121a;
            clip-path: inset(100% 0 0 0);
            animation: fillUp 1.2s forwards ease-in-out;
        }

        /* Neon glow on fill complete */
        .controller-fill-glow {
            fill: none;
            stroke: #00d4ff;
            stroke-width: 1;
            opacity: 0;
            filter: drop-shadow(0 0 6px rgba(0,212,255,0.6));
            animation: glowIn 0.4s forwards 1.2s;
        }

        .joystick-left, .dpad {
            fill: none;
            stroke: #00d4ff;
            stroke-width: 1.5;
            stroke-linecap: round;
            opacity: 0;
            animation: fadeIn 0.3s forwards 0.6s;
        }

        /* ABXY buttons with gaming colors */
        .btn-a { fill: #00e676; opacity:0; animation: btnPop 0.3s forwards 0.8s; }
        .btn-b { fill: #ff3d5a; opacity:0; animation: btnPop 0.3s forwards 0.9s; }
        .btn-x { fill: #00d4ff; opacity:0; animation: btnPop 0.3s forwards 1.0s; }
        .btn-y { fill: #feca57; opacity:0; animation: btnPop 0.3s forwards 1.1s; }

        .loader-text {
            color: #f0f0f0;
            font-family: 'Inter', sans-serif;
            font-weight: 900;
            margin-top: 24px;
            letter-spacing: 5px;
            font-size: 14px;
            text-transform: uppercase;
        }

        .loader-text span {
            color: #00d4ff;
        }

        .loader-bar-track {
            width: 140px;
            height: 3px;
            background: rgba(255,255,255,0.08);
            border-radius: 3px;
            margin: 16px auto 0;
            overflow: hidden;
        }

        .loader-bar-fill {
            width: 0%;
            height: 100%;
            background: linear-gradient(90deg, #00d4ff, #00e676);
            border-radius: 3px;
            animation: barFill 1.4s ease-in-out forwards;
            box-shadow: 0 0 8px rgba(0,212,255,0.5);
        }

        @keyframes fillUp { to { clip-path: inset(0% 0 0 0); } }
        @keyframes fadeIn { to { opacity: 1; } }
        @keyframes glowIn { to { opacity: 1; } }

        @keyframes btnPop {
            0% { opacity: 0; transform: scale(0); }
            70% { opacity: 1; transform: scale(1.3); }
            100% { opacity: 1; transform: scale(1); }
        }

        @keyframes barFill {
            0% { width: 0%; }
            60% { width: 70%; }
            100% { width: 100%; }
        }

        .shake-active { animation: controllerShake 0.4s ease-in-out; }

        @keyframes controllerShake {
            0%, 100% { transform: translateX(0); }
            25% { transform: translateX(-5px) rotate(-2deg); }
            75% { transform: translateX(5px) rotate(2deg); }
        }

        .loader-hidden {
            opacity: 0 !important;
            visibility: hidden !important;
            pointer-events: none;
        }
    `;
    document.head.appendChild(style);

    const loaderHTML = `
        <div id="loader-wrapper">
            <div class="controller-loader" id="controllerContainer">
                <svg viewBox="0 0 100 70" class="xbox-svg">
                    <path class="controller-outline" d="M30,10 Q50,5 70,10 Q90,15 95,35 Q100,60 80,65 Q70,65 60,50 L40,50 Q30,65 20,65 Q0,60 5,35 Q10,15 30,10 Z" />
                    <path class="controller-fill" d="M30,10 Q50,5 70,10 Q90,15 95,35 Q100,60 80,65 Q70,65 60,50 L40,50 Q30,65 20,65 Q0,60 5,35 Q10,15 30,10 Z" />
                    <path class="controller-fill-glow" d="M30,10 Q50,5 70,10 Q90,15 95,35 Q100,60 80,65 Q70,65 60,50 L40,50 Q30,65 20,65 Q0,60 5,35 Q10,15 30,10 Z" />

                    <circle class="joystick-left" cx="25" cy="25" r="4.5" />
                    <path class="dpad" d="M35,35 v7 M31.5,38.5 h7" />

                    <circle class="btn-x" cx="72" cy="25" r="3" />
                    <circle class="btn-y" cx="78" cy="19" r="3" />
                    <circle class="btn-b" cx="84" cy="25" r="3" />
                    <circle class="btn-a" cx="78" cy="31" r="3" />
                </svg>
                <div class="loader-text">SYR <span>SHOP</span> GAMES</div>
                <div class="loader-bar-track">
                    <div class="loader-bar-fill"></div>
                </div>
            </div>
        </div>
    `;

    document.addEventListener("DOMContentLoaded", function() {
        document.body.insertAdjacentHTML('afterbegin', loaderHTML);
        document.body.style.overflow = 'hidden';

        setTimeout(() => {
            const container = document.getElementById('controllerContainer');
            if (container) container.classList.add('shake-active');
        }, 1200);
    });

    window.addEventListener('load', function() {
        setTimeout(() => {
            const loader = document.getElementById('loader-wrapper');
            if (loader) {
                loader.classList.add('loader-hidden');
                document.body.style.overflow = '';
                setTimeout(() => loader.remove(), 600);
            }
        }, 1600);
    });
})();
