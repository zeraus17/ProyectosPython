class Equipo:
    def __init__(self, nombre_equipo, marca, modelo, tipo_equipo_, num_serie, descripcion_falla):
        self.nombre_equipo = nombre_equipo
        self.marca = marca
        self.modelo = modelo
        self.tipo_equipo = tipo_equipo_
        self.num_serie = num_serie
        self.descripcion_falla = descripcion_falla
        
    def listarEquipo(self):
        return f'''{self.nombre_equipo} de la marca{self.marca} 
    modelo: {self.modelo} 
    del tipo: {self.modelo} 
    con el número de serie: {self.num_serie} 
    Falla que tine: {self.descripcion_falla}'''