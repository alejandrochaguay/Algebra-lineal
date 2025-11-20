import base64
import io

import matplotlib.pyplot as plt
from flask import Flask, render_template, request

app = Flask(__name__)

# Diccionario de fórmulas
FORMULAS = {
    'mru': {
        'd': 'd = v × t',
        'v': 'v = d ÷ t',
        't': 't = d ÷ v'
    },
    'mrua': {
        'vf': 'v_f = v_i + a × t',
        'd': 'd = v_i × t + (a × t²) ÷ 2',
        'vf2': 'v_f² = v_i² + 2 × a × d',
        'a': 'a = (v_f - v_i) ÷ t',
        'vi': 'v_i = v_f - a × t'
    },
    'mcu': {
        'theta': 'θ = ω × t',
        'omega': 'ω = θ ÷ t',
        't': 't = θ ÷ ω',
        'ac': 'a_c = ω² × r'
    }
}


def crear_grafica(x, y, titulo, xlabel, ylabel):
    """Crea gráfica y la convierte a base64"""
    plt.figure(figsize=(8, 4))
    plt.plot(x, y, 'b-o', linewidth=2, markersize=6)
    plt.title(titulo, fontsize=14)
    plt.xlabel(xlabel, fontsize=12)
    plt.ylabel(ylabel, fontsize=12)
    plt.grid(True, alpha=0.3)

    img = io.BytesIO()
    plt.savefig(img, format='png', bbox_inches='tight', dpi=100)
    plt.close()
    img.seek(0)
    return base64.b64encode(img.getvalue()).decode()


@app.route('/', methods=['GET', 'POST'])
def index():
    resultado = None
    grafica = None
    formula_usada = None
    calculo_realizado = None

    if request.method == 'POST':
        try:
            movimiento = request.form.get('movimiento', 'mru')
            calcular = request.form.get('calcular', '')  # Qué variable calcular

            if movimiento == 'mru':

                distancia = request.form.get('distancia', '')
                velocidad = request.form.get('velocidad', '')
                tiempo = request.form.get('tiempo', '')


                d = float(distancia) if distancia else None
                v = float(velocidad) if velocidad else None
                t = float(tiempo) if tiempo else None

                if calcular == 'distancia' and v is not None and t is not None:
                    d = v * t
                    resultado = f"Distancia calculada: {d:.2f} m"
                    formula_usada = FORMULAS['mru']['d']
                    calculo_realizado = 'distancia'

                elif calcular == 'velocidad' and d is not None and t is not None:
                    if t != 0:
                        v = d / t
                        resultado = f"Velocidad calculada: {v:.2f} m/s"
                        formula_usada = FORMULAS['mru']['v']
                        calculo_realizado = 'velocidad'
                    else:
                        resultado = "Error: El tiempo no puede ser cero"

                elif calcular == 'tiempo' and d is not None and v is not None:
                    if v != 0:
                        t = d / v
                        resultado = f"Tiempo calculado: {t:.2f} s"
                        formula_usada = FORMULAS['mru']['t']
                        calculo_realizado = 'tiempo'
                    else:
                        resultado = "Error: La velocidad no puede ser cero"
                else:
                    resultado = "Error: Ingresa dos valores para calcular el tercero"

                # Generar gráfica si tenemos datos completos
                if calculo_realizado and d is not None and v is not None and t is not None and t > 0:
                    tiempo_puntos = [i * t / 10 for i in range(11)]
                    distancia_puntos = [v * tp for tp in tiempo_puntos]
                    grafica = crear_grafica(
                        tiempo_puntos, distancia_puntos,
                        'MRU - Distancia vs Tiempo', 'Tiempo (s)', 'Distancia (m)'
                    )

            elif movimiento == 'mrua':

                vi = request.form.get('velocidad_inicial', '')
                vf = request.form.get('velocidad_final', '')
                aceleracion = request.form.get('aceleracion', '')
                tiempo = request.form.get('tiempo_mrua', '')
                distancia = request.form.get('distancia_mrua', '')


                vi_val = float(vi) if vi else None
                vf_val = float(vf) if vf else None
                a_val = float(aceleracion) if aceleracion else None
                t_val = float(tiempo) if tiempo else None
                d_val = float(distancia) if distancia else None

                if calcular == 'velocidad_final' and vi_val is not None and a_val is not None and t_val is not None:
                    vf_val = vi_val + a_val * t_val
                    resultado = f"Velocidad final calculada: {vf_val:.2f} m/s"
                    formula_usada = FORMULAS['mrua']['vf']
                    calculo_realizado = 'velocidad_final'

                elif calcular == 'distancia' and vi_val is not None and a_val is not None and t_val is not None:
                    d_val = vi_val * t_val + 0.5 * a_val * t_val ** 2
                    resultado = f"Distancia calculada: {d_val:.2f} m"
                    formula_usada = FORMULAS['mrua']['d']
                    calculo_realizado = 'distancia'

                elif calcular == 'aceleracion' and vi_val is not None and vf_val is not None and t_val is not None:
                    if t_val != 0:
                        a_val = (vf_val - vi_val) / t_val
                        resultado = f"Aceleración calculada: {a_val:.2f} m/s²"
                        formula_usada = FORMULAS['mrua']['a']
                        calculo_realizado = 'aceleracion'
                    else:
                        resultado = "Error: El tiempo no puede ser cero"


                if calculo_realizado and t_val is not None and t_val > 0:
                    tiempo_puntos = [i * t_val / 10 for i in range(11)]
                    if calcular == 'distancia' or d_val is not None:
                        if vi_val is not None and a_val is not None:
                            distancia_puntos = [vi_val * tp + 0.5 * a_val * tp ** 2 for tp in tiempo_puntos]
                            grafica = crear_grafica(
                                tiempo_puntos, distancia_puntos,
                                'MRUA - Distancia vs Tiempo', 'Tiempo (s)', 'Distancia (m)'
                            )

            elif movimiento == 'mcu':
                theta = request.form.get('theta', '')
                omega = request.form.get('omega', '')
                tiempo = request.form.get('tiempo_mcu', '')

                theta_val = float(theta) if theta else None
                omega_val = float(omega) if omega else None
                t_val = float(tiempo) if tiempo else None

                if calcular == 'theta' and omega_val is not None and t_val is not None:
                    theta_val = omega_val * t_val
                    resultado = f"Ángulo calculado: {theta_val:.2f} rad"
                    formula_usada = FORMULAS['mcu']['theta']
                    calculo_realizado = 'theta'

                elif calcular == 'omega' and theta_val is not None and t_val is not None:
                    if t_val != 0:
                        omega_val = theta_val / t_val
                        resultado = f"Velocidad angular calculada: {omega_val:.2f} rad/s"
                        formula_usada = FORMULAS['mcu']['omega']
                        calculo_realizado = 'omega'
                    else:
                        resultado = "Error: El tiempo no puede ser cero"

                elif calcular == 'tiempo' and theta_val is not None and omega_val is not None:
                    if omega_val != 0:
                        t_val = theta_val / omega_val
                        resultado = f"Tiempo calculado: {t_val:.2f} s"
                        formula_usada = FORMULAS['mcu']['t']
                        calculo_realizado = 'tiempo'
                    else:
                        resultado = "Error: La velocidad angular no puede ser cero"

                if calculo_realizado and t_val is not None and t_val > 0 and omega_val is not None:
                    tiempo_puntos = [i * t_val / 10 for i in range(11)]
                    theta_puntos = [omega_val * tp for tp in tiempo_puntos]
                    grafica = crear_grafica(
                        tiempo_puntos, theta_puntos,
                        'MCU - Ángulo vs Tiempo', 'Tiempo (s)', 'Ángulo (rad)'
                    )

        except (ValueError, ZeroDivisionError) as e:
            resultado = f"Error en los cálculos: {str(e)}"
        except Exception as e:
            resultado = f"Error inesperado: {str(e)}"

    return render_template(
        'index.html',
        resultado=resultado,
        grafica=grafica,
        formula_usada=formula_usada,
        FORMULAS=FORMULAS
    )


if __name__ == '__main__':
    app.run(debug=True)