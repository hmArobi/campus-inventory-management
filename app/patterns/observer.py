# Observer interface
class StockObserver:
    def update(self, product):
        raise NotImplementedError


# Concrete Observer
class LowStockObserver(StockObserver):
    def update(self, product):
        if product["quantity"] <= product["min_stock"]:
            return (
                f'LOW STOCK ALERT: {product["name"]} '
                f'has only {product["quantity"]} left!'
            )

        return None


# Subject
class StockSubject:
    def __init__(self):
        self.observers = []

    def attach(self, observer):
        self.observers.append(observer)

    def notify(self, product):
        messages = []

        for observer in self.observers:
            message = observer.update(product)
            if message:
                messages.append(message)

        return messages


def notify_stock_changed(product):
    subject = StockSubject()
    subject.attach(LowStockObserver())
    return subject.notify(product)