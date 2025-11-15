"""
Sistema Bancario con Herencia y Polimorfismo
Autor: [Santiago Burgos]
Fecha: 2025
Curso: Ingeniería de Software FESC

Este módulo implementa un sistema bancario completo con diferentes tipos de cuentas,
aplicando conceptos de POO avanzada como herencia, polimorfismo y sobrecarga de operadores.
"""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Dict, Optional
import logging
import json

# Configuración del sistema de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('transacciones.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class CuentaBancaria(ABC):
    """
    Clase abstracta base para todas las cuentas bancarias.
    Define la interfaz común y comportamiento base para todas las cuentas.
    """
    
    _contador_cuentas = 0
    
    def __init__(self, titular: str, saldo_inicial: float = 0):
        """
        Inicializa una cuenta bancaria.
        
        Args:
            titular (str): Nombre del titular de la cuenta
            saldo_inicial (float): Saldo inicial de la cuenta
        """
        CuentaBancaria._contador_cuentas += 1
        self._numero_cuenta = f"{self.__class__.__name__}-{CuentaBancaria._contador_cuentas:03d}"
        self._titular = titular
        self._saldo = saldo_inicial
        self._historial_transacciones = []
        self._fecha_apertura = datetime.now()
        
        logger.info(f"Nueva cuenta creada: {self._numero_cuenta} para {self._titular}")
        self._registrar_transaccion("Apertura de cuenta", saldo_inicial)
    
    @property
    def numero_cuenta(self) -> str:
        """Retorna el número de cuenta."""
        return self._numero_cuenta
    
    @property
    def titular(self) -> str:
        """Retorna el nombre del titular."""
        return self._titular
    
    @property
    def saldo(self) -> float:
        """Retorna el saldo actual de la cuenta."""
        return self._saldo
    
    def depositar(self, monto: float) -> bool:
        """
        Realiza un depósito en la cuenta.
        
        Args:
            monto (float): Cantidad a depositar
            
        Returns:
            bool: True si el depósito fue exitoso
        """
        if monto <= 0:
            logger.error(f"Intento de depósito inválido: ${monto}")
            raise ValueError("El monto debe ser positivo")
        
        self._saldo += monto
        self._registrar_transaccion("Depósito", monto)
        logger.info(f"Depósito exitoso de ${monto:,.0f} en {self._numero_cuenta}")
        return True
    
    def retirar(self, monto: float) -> bool:
        """
        Realiza un retiro de la cuenta.
        
        Args:
            monto (float): Cantidad a retirar
            
        Returns:
            bool: True si el retiro fue exitoso
        """
        if monto <= 0:
            logger.error(f"Intento de retiro inválido: ${monto}")
            raise ValueError("El monto debe ser positivo")
        
        if self._saldo >= monto:
            self._saldo -= monto
            self._registrar_transaccion("Retiro", -monto)
            logger.info(f"Retiro exitoso de ${monto:,.0f} de {self._numero_cuenta}")
            return True
        
        logger.warning(f"Fondos insuficientes para retiro de ${monto:,.0f} en {self._numero_cuenta}")
        return False
    
    def _registrar_transaccion(self, tipo: str, monto: float):
        """
        Registra una transacción en el historial.
        
        Args:
            tipo (str): Tipo de transacción
            monto (float): Monto de la transacción
        """
        transaccion = {
            'fecha': datetime.now().isoformat(),
            'tipo': tipo,
            'monto': monto,
            'saldo_resultante': self._saldo
        }
        self._historial_transacciones.append(transaccion)
    
    @abstractmethod
    def calcular_interes(self) -> float:
        """Calcula el interés generado por la cuenta."""
        pass
    
    @abstractmethod
    def aplicar_comision(self) -> float:
        """Aplica la comisión correspondiente a la cuenta."""
        pass
    
    def __str__(self) -> str:
        """Representación en string de la cuenta."""
        return f"{self._numero_cuenta}: Saldo: ${self._saldo:,.0f}"
    
    def __repr__(self) -> str:
        """Representación técnica de la cuenta."""
        return f"{self.__class__.__name__}(titular='{self._titular}', saldo={self._saldo})"
    
    # Sobrecarga de operadores
    def __add__(self, other):
        """
        Sobrecarga del operador + para transferencias entre cuentas.
        Uso: cuenta1 + 1000 transfiere 1000 de cuenta1 a self
        """
        if isinstance(other, (int, float)):
            # Depositar dinero en esta cuenta
            self.depositar(other)
            return self
        elif isinstance(other, CuentaBancaria):
            # Transferir todo el saldo de other a self
            monto = other.saldo
            if other.retirar(monto):
                self.depositar(monto)
                logger.info(f"Transferencia de ${monto:,.0f} de {other.numero_cuenta} a {self.numero_cuenta}")
            return self
        else:
            raise TypeError("Operación no soportada")
    
    def __gt__(self, other):
        """
        Sobrecarga del operador > para comparar saldos.
        """
        if isinstance(other, CuentaBancaria):
            return self._saldo > other._saldo
        elif isinstance(other, (int, float)):
            return self._saldo > other
        else:
            raise TypeError("Comparación no soportada")
    
    def __lt__(self, other):
        """Sobrecarga del operador < para comparar saldos."""
        if isinstance(other, CuentaBancaria):
            return self._saldo < other._saldo
        elif isinstance(other, (int, float)):
            return self._saldo < other
        else:
            raise TypeError("Comparación no soportada")
    
    def __eq__(self, other):
        """Sobrecarga del operador == para comparar saldos."""
        if isinstance(other, CuentaBancaria):
            return self._saldo == other._saldo
        elif isinstance(other, (int, float)):
            return self._saldo == other
        else:
            return False


class CuentaAhorro(CuentaBancaria):
    """
    Cuenta de ahorros con interés del 2% anual.
    No permite sobregiros y genera intereses mensuales.
    """
    
    TASA_INTERES_ANUAL = 0.02  # 2% anual
    
    def __init__(self, titular: str, saldo_inicial: float = 0):
        """Inicializa una cuenta de ahorros."""
        super().__init__(titular, saldo_inicial)
        self._interes_acumulado = 0
        logger.info(f"Cuenta de Ahorros creada con tasa de {self.TASA_INTERES_ANUAL*100}% anual")
    
    def calcular_interes(self) -> float:
        """
        Calcula el interés mensual de la cuenta.
        
        Returns:
            float: Interés generado
        """
        interes_mensual = self._saldo * (self.TASA_INTERES_ANUAL / 12)
        self._interes_acumulado += interes_mensual
        self._saldo += interes_mensual
        self._registrar_transaccion("Interés", interes_mensual)
        logger.info(f"Interés calculado: ${interes_mensual:,.2f} para {self._numero_cuenta}")
        return interes_mensual
    
    def aplicar_comision(self) -> float:
        """
        Las cuentas de ahorro no tienen comisión.
        
        Returns:
            float: 0 (sin comisión)
        """
        return 0
    
    def retirar(self, monto: float) -> bool:
        """
        Realiza un retiro, no permite sobregiros.
        
        Args:
            monto (float): Cantidad a retirar
            
        Returns:
            bool: True si el retiro fue exitoso
        """
        if monto > self._saldo:
            logger.warning(f"Retiro denegado: fondos insuficientes en cuenta de ahorros {self._numero_cuenta}")
            return False
        return super().retirar(monto)
    
    def __str__(self) -> str:
        """Representación en string de la cuenta de ahorros."""
        return f"CuentaAhorro-{self._numero_cuenta[-3:]}: Saldo: ${self._saldo:,.0f} (Interés: {self.TASA_INTERES_ANUAL*100}%)"


class CuentaCorriente(CuentaBancaria):
    """
    Cuenta corriente con límite de sobregiro y comisión por mantenimiento.
    Permite sobregiros hasta el límite establecido.
    """
    
    COMISION_MENSUAL = 15000  # $15,000 COP
    LIMITE_SOBREGIRO_DEFAULT = 500000  # $500,000 COP
    
    def __init__(self, titular: str, saldo_inicial: float = 0, limite_sobregiro: float = None):
        """
        Inicializa una cuenta corriente.
        
        Args:
            titular (str): Nombre del titular
            saldo_inicial (float): Saldo inicial
            limite_sobregiro (float): Límite de sobregiro permitido
        """
        super().__init__(titular, saldo_inicial)
        self._limite_sobregiro = limite_sobregiro or self.LIMITE_SOBREGIRO_DEFAULT
        self._sobregiro_usado = 0
        logger.info(f"Cuenta Corriente creada con límite de sobregiro: ${self._limite_sobregiro:,.0f}")
    
    def calcular_interes(self) -> float:
        """
        Las cuentas corrientes no generan interés.
        
        Returns:
            float: 0 (sin interés)
        """
        return 0
    
    def aplicar_comision(self) -> float:
        """
        Aplica la comisión mensual de mantenimiento.
        
        Returns:
            float: Monto de la comisión aplicada
        """
        if self._saldo >= self.COMISION_MENSUAL:
            self._saldo -= self.COMISION_MENSUAL
            self._registrar_transaccion("Comisión", -self.COMISION_MENSUAL)
            logger.info(f"Comisión de ${self.COMISION_MENSUAL:,.0f} aplicada a {self._numero_cuenta}")
            return self.COMISION_MENSUAL
        else:
            comision_parcial = self._saldo
            self._saldo = 0
            self._sobregiro_usado += (self.COMISION_MENSUAL - comision_parcial)
            self._registrar_transaccion("Comisión (con sobregiro)", -self.COMISION_MENSUAL)
            logger.warning(f"Comisión aplicada usando sobregiro en {self._numero_cuenta}")
            return self.COMISION_MENSUAL
    
    def retirar(self, monto: float) -> bool:
        """
        Realiza un retiro, permite sobregiros hasta el límite.
        
        Args:
            monto (float): Cantidad a retirar
            
        Returns:
            bool: True si el retiro fue exitoso
        """
        disponible = self._saldo + self._limite_sobregiro - self._sobregiro_usado
        
        if monto <= 0:
            raise ValueError("El monto debe ser positivo")
        
        if monto <= disponible:
            if monto <= self._saldo:
                self._saldo -= monto
            else:
                diferencia = monto - self._saldo
                self._saldo = 0
                self._sobregiro_usado += diferencia
            
            self._registrar_transaccion("Retiro", -monto)
            logger.info(f"Retiro exitoso de ${monto:,.0f} de {self._numero_cuenta}")
            
            if self._sobregiro_usado > 0:
                logger.warning(f"Sobregiro usado: ${self._sobregiro_usado:,.0f}")
            
            return True
        
        logger.error(f"Retiro denegado: excede límite de sobregiro en {self._numero_cuenta}")
        return False
    
    def depositar(self, monto: float) -> bool:
        """
        Realiza un depósito, primero cubre el sobregiro si existe.
        
        Args:
            monto (float): Cantidad a depositar
            
        Returns:
            bool: True si el depósito fue exitoso
        """
        if monto <= 0:
            raise ValueError("El monto debe ser positivo")
        
        if self._sobregiro_usado > 0:
            if monto <= self._sobregiro_usado:
                self._sobregiro_usado -= monto
                logger.info(f"Depósito de ${monto:,.0f} aplicado a sobregiro en {self._numero_cuenta}")
            else:
                excedente = monto - self._sobregiro_usado
                self._sobregiro_usado = 0
                self._saldo += excedente
                logger.info(f"Sobregiro cubierto, saldo actual: ${self._saldo:,.0f}")
        else:
            self._saldo += monto
        
        self._registrar_transaccion("Depósito", monto)
        return True
    
    def __str__(self) -> str:
        """Representación en string de la cuenta corriente."""
        sobregiro_str = f" (Sobregiro usado: ${self._sobregiro_usado:,.0f})" if self._sobregiro_usado > 0 else ""
        return f"CuentaCorriente-{self._numero_cuenta[-3:]}: Saldo: ${self._saldo:,.0f}{sobregiro_str}"


class CuentaInversion(CuentaBancaria):
    """
    Cuenta de inversión con portafolio de acciones y cálculo de rendimientos.
    Permite gestionar un portafolio de inversiones con rendimiento variable.
    """
    
    COMISION_TRANSACCION = 0.01  # 1% por transacción
    
    def __init__(self, titular: str, saldo_inicial: float = 0):
        """
        Inicializa una cuenta de inversión.
        
        Args:
            titular (str): Nombre del titular
            saldo_inicial (float): Saldo inicial
        """
        super().__init__(titular, saldo_inicial)
        self._portafolio = {}  # {simbolo: {'cantidad': int, 'precio_compra': float}}
        self._rendimiento_total = 0
        self._rendimiento_porcentaje = 0
        logger.info(f"Cuenta de Inversión creada para {titular}")
    
    def comprar_accion(self, simbolo: str, cantidad: int, precio: float) -> bool:
        """
        Compra acciones para el portafolio.
        
        Args:
            simbolo (str): Símbolo de la acción
            cantidad (int): Número de acciones a comprar
            precio (float): Precio por acción
            
        Returns:
            bool: True si la compra fue exitosa
        """
        costo_total = cantidad * precio
        comision = costo_total * self.COMISION_TRANSACCION
        costo_con_comision = costo_total + comision
        
        if self._saldo >= costo_con_comision:
            self._saldo -= costo_con_comision
            
            if simbolo in self._portafolio:
                # Promedio ponderado del precio
                actual = self._portafolio[simbolo]
                total_acciones = actual['cantidad'] + cantidad
                precio_promedio = ((actual['cantidad'] * actual['precio_compra']) + 
                                 (cantidad * precio)) / total_acciones
                self._portafolio[simbolo] = {
                    'cantidad': total_acciones,
                    'precio_compra': precio_promedio
                }
            else:
                self._portafolio[simbolo] = {
                    'cantidad': cantidad,
                    'precio_compra': precio
                }
            
            self._registrar_transaccion(f"Compra {simbolo}", -costo_con_comision)
            logger.info(f"Compra exitosa: {cantidad} acciones de {simbolo} a ${precio:,.2f}")
            return True
        
        logger.warning(f"Fondos insuficientes para comprar {cantidad} acciones de {simbolo}")
        return False
    
    def vender_accion(self, simbolo: str, cantidad: int, precio: float) -> bool:
        """
        Vende acciones del portafolio.
        
        Args:
            simbolo (str): Símbolo de la acción
            cantidad (int): Número de acciones a vender
            precio (float): Precio de venta por acción
            
        Returns:
            bool: True si la venta fue exitosa
        """
        if simbolo not in self._portafolio:
            logger.error(f"No se tienen acciones de {simbolo}")
            return False
        
        if self._portafolio[simbolo]['cantidad'] < cantidad:
            logger.error(f"No se tienen suficientes acciones de {simbolo}")
            return False
        
        ingreso_bruto = cantidad * precio
        comision = ingreso_bruto * self.COMISION_TRANSACCION
        ingreso_neto = ingreso_bruto - comision
        
        # Calcular ganancia/pérdida
        precio_compra = self._portafolio[simbolo]['precio_compra']
        ganancia = (precio - precio_compra) * cantidad - comision
        self._rendimiento_total += ganancia
        
        self._saldo += ingreso_neto
        self._portafolio[simbolo]['cantidad'] -= cantidad
        
        if self._portafolio[simbolo]['cantidad'] == 0:
            del self._portafolio[simbolo]
        
        self._registrar_transaccion(f"Venta {simbolo}", ingreso_neto)
        logger.info(f"Venta exitosa: {cantidad} acciones de {simbolo} a ${precio:,.2f} (Ganancia: ${ganancia:,.2f})")
        return True
    
    def calcular_interes(self) -> float:
        """
        Calcula el rendimiento del portafolio (simulado).
        
        Returns:
            float: Rendimiento generado
        """
        # Simulamos un rendimiento aleatorio del mercado
        import random
        rendimiento_mercado = random.uniform(-0.02, 0.15) / 12  # Entre -2% y 15% anual
        
        valor_portafolio = sum(
            activo['cantidad'] * activo['precio_compra'] 
            for activo in self._portafolio.values()
        )
        
        rendimiento = valor_portafolio * rendimiento_mercado
        self._rendimiento_total += rendimiento
        
        if valor_portafolio > 0:
            self._rendimiento_porcentaje = (self._rendimiento_total / valor_portafolio) * 100
        
        logger.info(f"Rendimiento del portafolio: ${rendimiento:,.2f} ({rendimiento_mercado*100:.2f}% mensual)")
        return rendimiento
    
    def aplicar_comision(self) -> float:
        """
        Aplica comisión de mantenimiento del portafolio.
        
        Returns:
            float: Comisión aplicada
        """
        # Comisión basada en el valor del portafolio
        valor_portafolio = sum(
            activo['cantidad'] * activo['precio_compra'] 
            for activo in self._portafolio.values()
        )
        
        comision = valor_portafolio * 0.001  # 0.1% mensual
        if self._saldo >= comision:
            self._saldo -= comision
            self._registrar_transaccion("Comisión custodia", -comision)
            logger.info(f"Comisión de custodia: ${comision:,.2f}")
            return comision
        return 0
    
    def obtener_valor_portafolio(self) -> float:
        """
        Calcula el valor total del portafolio.
        
        Returns:
            float: Valor total del portafolio
        """
        return sum(
            activo['cantidad'] * activo['precio_compra'] 
            for activo in self._portafolio.values()
        )
    
    def __str__(self) -> str:
        """Representación en string de la cuenta de inversión."""
        valor_portafolio = self.obtener_valor_portafolio()
        valor_total = self._saldo + valor_portafolio
        return (f"CuentaInversion-{self._numero_cuenta[-3:]}: "
                f"Saldo: ${valor_total:,.0f} "
                f"(Rendimiento: {self._rendimiento_porcentaje:.1f}%)")


def procesar_cuentas(cuentas: List[CuentaBancaria]):
    """
    Función polimórfica que procesa una lista de cuentas aplicando operaciones mensuales.
    
    Args:
        cuentas (List[CuentaBancaria]): Lista de cuentas a procesar
    """
    print("\n" + "="*60)
    print("PROCESAMIENTO MENSUAL DE CUENTAS")
    print("="*60)
    
    total_intereses = 0
    total_comisiones = 0
    
    for cuenta in cuentas:
        print(f"\nProcesando: {cuenta.numero_cuenta}")
        print("-" * 40)
        
        # Aplicar interés (polimorfismo en acción)
        interes = cuenta.calcular_interes()
        total_intereses += interes
        if interes > 0:
            print(f"  ✓ Interés aplicado: ${interes:,.2f}")
        
        # Aplicar comisión (polimorfismo en acción)
        comision = cuenta.aplicar_comision()
        total_comisiones += comision
        if comision > 0:
            print(f"  ✓ Comisión aplicada: ${comision:,.2f}")
        
        print(f"  Estado final: {cuenta}")
    
    print("\n" + "="*60)
    print(f"RESUMEN DEL PROCESAMIENTO")
    print(f"  Total intereses generados: ${total_intereses:,.2f}")
    print(f"  Total comisiones cobradas: ${total_comisiones:,.2f}")
    print("="*60)


def transferir_entre_cuentas(origen: CuentaBancaria, destino: CuentaBancaria, monto: float):
    """
    Realiza una transferencia entre dos cuentas usando sobrecarga de operadores.
    
    Args:
        origen (CuentaBancaria): Cuenta de origen
        destino (CuentaBancaria): Cuenta de destino
        monto (float): Monto a transferir
    """
    print(f"\nTransferencia de ${monto:,.0f}")
    print(f"De: {origen.numero_cuenta} (Saldo: ${origen.saldo:,.0f})")
    print(f"A: {destino.numero_cuenta} (Saldo: ${destino.saldo:,.0f})")
    
    if origen.retirar(monto):
        destino + monto  # Usando sobrecarga del operador +
        print("✓ Transferencia exitosa")
        print(f"Nuevos saldos:")
        print(f"  {origen.numero_cuenta}: ${origen.saldo:,.0f}")
        print(f"  {destino.numero_cuenta}: ${destino.saldo:,.0f}")
    else:
        print("✗ Transferencia fallida: fondos insuficientes")


def menu_interactivo():
    """
    Menú interactivo para probar todas las funcionalidades del sistema bancario.
    """
    cuentas = {}
    
    while True:
        print("\n" + "="*60)
        print("SISTEMA BANCARIO - MENÚ PRINCIPAL")
        print("="*60)
        print("1. Crear cuenta")
        print("2. Depositar")
        print("3. Retirar")
        print("4. Transferir entre cuentas")
        print("5. Comprar acciones (solo cuenta inversión)")
        print("6. Vender acciones (solo cuenta inversión)")
        print("7. Comparar saldos de cuentas")
        print("8. Procesar cuentas (aplicar intereses y comisiones)")
        print("9. Ver estado de todas las cuentas")
        print("10. Generar transacciones de prueba")
        print("0. Salir")
        print("="*60)
        
        try:
            opcion = input("\nSeleccione una opción: ")
            
            if opcion == "0":
                print("\n¡Gracias por usar el Sistema Bancario!")
                break
            
            elif opcion == "1":
                print("\nTIPOS DE CUENTA:")
                print("1. Cuenta de Ahorros")
                print("2. Cuenta Corriente")
                print("3. Cuenta de Inversión")
                
                tipo = input("Seleccione tipo de cuenta: ")
                titular = input("Nombre del titular: ")
                saldo = float(input("Saldo inicial: $"))
                
                if tipo == "1":
                    cuenta = CuentaAhorro(titular, saldo)
                elif tipo == "2":
                    limite = float(input("Límite de sobregiro (Enter para default): ") or 500000)
                    cuenta = CuentaCorriente(titular, saldo, limite)
                elif tipo == "3":
                    cuenta = CuentaInversion(titular, saldo)
                else:
                    print("Tipo de cuenta inválido")
                    continue
                
                cuentas[cuenta.numero_cuenta] = cuenta
                print(f"\n✓ Cuenta creada exitosamente: {cuenta}")
            
            elif opcion == "2":
                if not cuentas:
                    print("\nNo hay cuentas registradas")
                    continue
                
                print("\nCuentas disponibles:")
                for num, cuenta in cuentas.items():
                    print(f"  {num}: {cuenta.titular}")
                
                num_cuenta = input("Número de cuenta: ")
                if num_cuenta in cuentas:
                    monto = float(input("Monto a depositar: $"))
                    cuentas[num_cuenta].depositar(monto)
                    print(f"✓ Depósito exitoso. Nuevo saldo: ${cuentas[num_cuenta].saldo:,.0f}")
                else:
                    print("Cuenta no encontrada")
            
            elif opcion == "3":
                if not cuentas:
                    print("\nNo hay cuentas registradas")
                    continue
                
                print("\nCuentas disponibles:")
                for num, cuenta in cuentas.items():
                    print(f"  {num}: {cuenta.titular} - Saldo: ${cuenta.saldo:,.0f}")
                
                num_cuenta = input("Número de cuenta: ")
                if num_cuenta in cuentas:
                    monto = float(input("Monto a retirar: $"))
                    if cuentas[num_cuenta].retirar(monto):
                        print(f"✓ Retiro exitoso. Nuevo saldo: ${cuentas[num_cuenta].saldo:,.0f}")
                    else:
                        print("✗ Retiro fallido: fondos insuficientes")
                else:
                    print("Cuenta no encontrada")
            
            elif opcion == "4":
                if len(cuentas) < 2:
                    print("\nSe necesitan al menos 2 cuentas para transferir")
                    continue
                
                print("\nCuentas disponibles:")
                for num, cuenta in cuentas.items():
                    print(f"  {num}: {cuenta.titular} - Saldo: ${cuenta.saldo:,.0f}")
                
                origen = input("Cuenta origen: ")
                destino = input("Cuenta destino: ")
                
                if origen in cuentas and destino in cuentas:
                    monto = float(input("Monto a transferir: $"))
                    transferir_entre_cuentas(cuentas[origen], cuentas[destino], monto)
                else:
                    print("Una o ambas cuentas no existen")
            
            elif opcion == "5":
                # Comprar acciones
                inversiones = {k: v for k, v in cuentas.items() if isinstance(v, CuentaInversion)}
                if not inversiones:
                    print("\nNo hay cuentas de inversión disponibles")
                    continue
                
                print("\nCuentas de inversión:")
                for num, cuenta in inversiones.items():
                    print(f"  {num}: {cuenta.titular} - Saldo: ${cuenta.saldo:,.0f}")
                
                num_cuenta = input("Número de cuenta: ")
                if num_cuenta in inversiones:
                    simbolo = input("Símbolo de la acción: ").upper()
                    cantidad = int(input("Cantidad de acciones: "))
                    precio = float(input("Precio por acción: $"))
                    
                    if inversiones[num_cuenta].comprar_accion(simbolo, cantidad, precio):
                        print(f"✓ Compra exitosa de {cantidad} acciones de {simbolo}")
                    else:
                        print("✗ Compra fallida: fondos insuficientes")
                else:
                    print("Cuenta no encontrada")
            
            elif opcion == "6":
                # Vender acciones
                inversiones = {k: v for k, v in cuentas.items() if isinstance(v, CuentaInversion)}
                if not inversiones:
                    print("\nNo hay cuentas de inversión disponibles")
                    continue
                
                print("\nCuentas de inversión:")
                for num, cuenta in inversiones.items():
                    print(f"  {num}: {cuenta.titular}")
                    if cuenta._portafolio:
                        print("  Portafolio:")
                        for simbolo, info in cuenta._portafolio.items():
                            print(f"    {simbolo}: {info['cantidad']} acciones a ${info['precio_compra']:,.2f}")
                    else:
                        print("  Sin acciones")
                
                num_cuenta = input("Número de cuenta: ")
                if num_cuenta in inversiones:
                    simbolo = input("Símbolo de la acción a vender: ").upper()
                    cantidad = int(input("Cantidad de acciones: "))
                    precio = float(input("Precio de venta por acción: $"))
                    
                    if inversiones[num_cuenta].vender_accion(simbolo, cantidad, precio):
                        print(f"✓ Venta exitosa de {cantidad} acciones de {simbolo}")
                    else:
                        print("✗ Venta fallida")
                else:
                    print("Cuenta no encontrada")
            
            elif opcion == "7":
                if len(cuentas) < 2:
                    print("\nSe necesitan al menos 2 cuentas para comparar")
                    continue
                
                print("\nComparación de saldos:")
                lista_cuentas = list(cuentas.values())
                lista_cuentas.sort(key=lambda x: x.saldo, reverse=True)
                
                for i, cuenta in enumerate(lista_cuentas, 1):
                    print(f"{i}. {cuenta}")
                
                # Usando sobrecarga de operadores para comparar
                if len(lista_cuentas) >= 2:
                    if lista_cuentas[0] > lista_cuentas[1]:
                        print(f"\n{lista_cuentas[0].numero_cuenta} tiene mayor saldo que {lista_cuentas[1].numero_cuenta}")
            
            elif opcion == "8":
                if not cuentas:
                    print("\nNo hay cuentas para procesar")
                    continue
                
                procesar_cuentas(list(cuentas.values()))
            
            elif opcion == "9":
                if not cuentas:
                    print("\nNo hay cuentas registradas")
                    continue
                
                print("\n" + "="*60)
                print("ESTADO DE CUENTAS")
                print("="*60)
                for cuenta in cuentas.values():
                    print(cuenta)
                    if isinstance(cuenta, CuentaCorriente) and cuenta._sobregiro_usado > 0:
                        print(f"  ⚠ Sobregiro usado: ${cuenta._sobregiro_usado:,.0f}")
                    elif isinstance(cuenta, CuentaInversion) and cuenta._portafolio:
                        valor_portafolio = cuenta.obtener_valor_portafolio()
                        print(f"  📊 Valor portafolio: ${valor_portafolio:,.0f}")
            
            elif opcion == "10":
                print("\n✓ Generando transacciones de prueba...")
                
                # Crear cuentas de prueba si no existen
                if len(cuentas) < 3:
                    c1 = CuentaAhorro("Juan Pérez", 1000000)
                    c2 = CuentaCorriente("María García", 500000)
                    c3 = CuentaInversion("Carlos López", 5000000)
                    
                    cuentas[c1.numero_cuenta] = c1
                    cuentas[c2.numero_cuenta] = c2
                    cuentas[c3.numero_cuenta] = c3
                    
                    # Realizar transacciones
                    c1.depositar(200000)
                    c2.retirar(100000)
                    c3.comprar_accion("AAPL", 10, 150000)
                    c3.comprar_accion("GOOGL", 5, 280000)
                    
                    transferir_entre_cuentas(c1, c2, 150000)
                    
                    c2.retirar(600000)  # Usando sobregiro
                    c3.vender_accion("AAPL", 5, 160000)
                    
                    procesar_cuentas([c1, c2, c3])
                    
                print("✓ Transacciones de prueba completadas")
                print("  Revise el archivo 'transacciones.log' para ver el registro completo")
            
            else:
                print("\n⚠ Opción inválida")
        
        except ValueError as e:
            print(f"\n⚠ Error de valor: {e}")
        except Exception as e:
            print(f"\n⚠ Error inesperado: {e}")
            logger.error(f"Error en menú: {e}")


def main():
    """
    Función principal del programa.
    """
    print("="*60)
    print("SISTEMA BANCARIO CON HERENCIA Y POLIMORFISMO")
    print("Ingeniería de Software - FESC")
    print("="*60)
    
    menu_interactivo()
    
    print("\n" + "="*60)
    print("Sesión finalizada. ¡Hasta pronto!")
    print("="*60)


if __name__ == "__main__":
    main()
