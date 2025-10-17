class BrokerStub:
    def preview_order(self, recommendation):
        return {'status':'OK','note':'Simulated preview only','would_route': True}
