from direct.showbase.ShowBase import ShowBase
from panda3d.core import AmbientLight, DirectionalLight, LVector3, loadPrcFileData

loadPrcFileData("", "model-cache-dir ")
loadPrcFileData("", "model-cache-textures 0")

class MusicBox(ShowBase):
    def __init__(self):
        super().__init__()


        # Camera setup
        self.disableMouse()
        self.camera.setPos(-9.5, 12, 13)
        self.camera.setHpr(-141, -40, -130)
        # self.camera.lookAt(2, 0, 2)


        # Scene setup
        self.load_models()
        self.setup_lights()
        self.start_animation()
        #    self.taskMgr.add(YOUR_METHOD, "JUST YOUR TASK NAME")
        self.taskMgr.add(self.your_method_is, "Micah")

    def your_method_is(self, task):
        # print(self.camera.getPos())
        # print(self.camera.getHpr())

        self.spinning_part = self.musicbox.find("**/SpinningPart")
        self.spinning_part.setR(self.spinning_part.getR() + 1)

        return task.cont

    # --------------------------------------------------
    # Models
    # --------------------------------------------------
    def load_models(self):
        # Load musicbox base (OBJ only)
        self.musicbox = self.loader.loadModel("assets/MusicBox.obj")
        self.musicbox.reparentTo(self.render)
        self.musicbox.setHpr(0, -10, 0)


    # --------------------------------------------------
    # Lighting
    # --------------------------------------------------
    def setup_lights(self):
        ambient = AmbientLight("ambient")
        ambient.setColor((0.4, 0.4, 0.4, 1))


        directional = DirectionalLight("directional")
        directional.setDirection(LVector3(-1, 1, -1))
        directional.setColor((0.9, 0.9, 0.9, 1))

        directional2 = DirectionalLight("directional")
        directional2.setDirection(LVector3(1,-1,1))
        directional2.setColor((0.9, 0.9, 0.9, 1))


        self.render.setLight(self.render.attachNewNode(ambient))
        self.render.setLight(self.render.attachNewNode(directional))
        self.render.setLight(self.render.attachNewNode(directional2))


    # --------------------------------------------------
    # Animation
    # --------------------------------------------------
    def start_animation(self): pass


app = MusicBox()
app.run()
