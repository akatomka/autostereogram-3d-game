from panda3d.core import WindowProperties, Vec3, CardMaker, NodePath
from panda3d.core import Shader
from direct.showbase.ShowBase import ShowBase
from direct.task import Task

class DepthMapDemo(ShowBase):
    def __init__(self):
        super().__init__()

        # Hide mouse
        props = WindowProperties()
        props.setCursorHidden(True)
        self.win.requestProperties(props)

        # scene setup
        cm = CardMaker("floor")
        cm.setFrame(-10, 10, -10, 10)
        floor = self.render.attachNewNode(cm.generate())
        floor.setPos(0, 0, 0)
        floor.setHpr(0, -90, 0)
        floor.setColor(0.5, 0.5, 0.5, 1)

        cube = self.loader.loadModel("models/box")
        cube.reparentTo(self.render)
        cube.setScale(1)
        cube.setPos(2, 5, 0.5)

        self.cam.setPos(0, -5, 1.5)
        self.camLens.setNear(0.1)
        self.camLens.setFar(20)

        # Movement
        self.speed = 5
        self.key_map = {"w": False, "s": False, "a": False, "d": False}
        for key in self.key_map:
            self.accept(key, self.set_key, [key, True])
            self.accept(f"{key}-up", self.set_key, [key, False])

        # Depth shader
        depth_shader = Shader.make(Shader.SL_GLSL,
            vertex="""
                #version 130
                in vec4 p3d_Vertex;
                uniform mat4 p3d_ModelViewProjectionMatrix;
                void main() {
                    gl_Position = p3d_ModelViewProjectionMatrix * p3d_Vertex;
                }
            """,
            fragment="""
                #version 130
                uniform float near;
                uniform float far;
                void main() {
                    float z = gl_FragCoord.z;
                    float depth = (2.0 * near) / (far + near - z * (far - near));
                    depth = 1.0 - depth;  // flip: closer = white, farther = black
                    gl_FragColor = vec4(vec3(depth), 1.0);
                }
            """
        )

        self.render.setShader(depth_shader)
        self.render.setShaderInput("near", self.camLens.getNear())
        self.render.setShaderInput("far", self.camLens.getFar())

        self.taskMgr.add(self.update, "update-task")

    def set_key(self, key, value):
        self.key_map[key] = value

    def update(self, task):
        dt = globalClock.getDt()
        dir = Vec3(0, 0, 0)
        if self.key_map["w"]:
            dir.y += 1
        if self.key_map["s"]:
            dir.y -= 1
        if self.key_map["a"]:
            dir.x -= 1
        if self.key_map["d"]:
            dir.x += 1

        if dir.length() > 0:
            dir.normalize()
            self.cam.setPos(self.cam, dir * self.speed * dt)

        if self.mouseWatcherNode.hasMouse():
            md = self.win.getPointer(0)
            x = md.getX()
            y = md.getY()
            self.cam.setH(self.cam.getH() - (x - self.win.getXSize()/2) * 0.1)
            self.cam.setP(self.cam.getP() - (y - self.win.getYSize()/2) * 0.1)
            self.win.movePointer(0, int(self.win.getXSize()/2), int(self.win.getYSize()/2))

        return Task.cont

if __name__ == "__main__":
    demo = DepthMapDemo()
    demo.run()