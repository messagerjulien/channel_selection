import yaml

class Parameters:
    """This class allows the model to use the hyperparameters stored in hparams.yaml. Furthermore, the hyperparamters can be called as attributes of the class."""
    def __init__(self, yaml_file):
        self.yaml_file = yaml_file
        self.params = self.load_yaml()

    def load_yaml(self):
        """Charge les hyperparamètres à partir d'un fichier YAML"""
        with open(self.yaml_file, 'r') as file:
            return yaml.safe_load(file)

    def __getattr__(self, key):
        """Permet d'accéder aux hyperparamètres comme des attributs"""
        if key in self.params:
            value = self.params[key]
            if isinstance(value, dict):
                return Parameters.from_dict(value)
            return value
        raise AttributeError(f"'Hyperparameters' object has no attribute '{key}'")

    @classmethod
    def from_dict(cls, params_dict):
        """Creates an object 'Hyperparameters' from a dictionary."""
        obj = cls.__new__(cls) 
        obj.params = params_dict
        return obj

    def __repr__(self):
        return f"Parameters({self.params})"